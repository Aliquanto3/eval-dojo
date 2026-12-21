"""Import des jugements d'une campagne du banc (CAP-8, AD-9, AD-19, AD-21).

Chaque dossier ``judgment-<juge>/`` qui n'est pas un rejeu forme un lot et une transaction :
le lot, la campagne (``dataset``), le manifeste, les items nés des lignes, puis les
verdicts. Un lot refusé entier est enregistré ``failed`` avec son motif, sans aucune
ligne ; les autres dossiers continuent. Un dossier déjà importé sous ce ``bench_commit`` est
ignoré, refusé ou remplacé selon ``app.ingest.reimport`` (story 8.5).
"""

from __future__ import annotations

from dataclasses import dataclass
from dataclasses import replace as replace_fields
from typing import Literal

from evaldojo.app.ingest.reimport import (
    Decision,
    RetryError,
    batch_to_retry,
    batch_transaction,
    decide,
    retry_warning,
)
from evaldojo.domain.ids import new_id
from evaldojo.domain.measure import Dataset, ImportBatch, Item
from evaldojo.ports.bench_source import (
    BenchSource,
    CommitAncestry,
    JudgmentFolderRead,
    JudgmentFolderRef,
)
from evaldojo.ports.measure_reader import MeasureReader
from evaldojo.ports.measure_store import MeasureConflictError, MeasureSession

# Contrat (texte exact) : un dossier de rejeu est sauté sans lot jusqu'à CAP-10 (story 10.1).
REPLAY_SKIPPED = "rejeu : pris en charge par CAP-10"
NULL_CODE_COMMIT = "code_commit nul : ascendance non vérifiable"

FolderStatus = Literal["committed", "failed", "skipped", "ignored", "refused"]


@dataclass(frozen=True, kw_only=True)
class FolderReport:
    """Compte rendu d'un dossier : lignes acceptées, refusées avec motif, avertissements."""

    folder: str
    status: FolderStatus
    accepted: int = 0
    refused: int = 0
    reasons: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    batch_id: str | None = None
    message: str | None = None  # lot ignoré ou refusé au réimport : pourquoi (8.5)


def _ancestry_warnings(
    read: JudgmentFolderRead, ancestry: CommitAncestry | None, bench_commit: str
) -> tuple[str, ...]:
    if ancestry is None or read.manifest is None:
        return ()
    code_commit = read.manifest.code_commit
    if code_commit is None:
        return (NULL_CODE_COMMIT,)
    problem = ancestry.ancestry_problem(code_commit, bench_commit)
    return () if problem is None else (problem,)


def _failed(
    session: MeasureSession,
    folder: JudgmentFolderRef,
    read: JudgmentFolderRead,
    batch_id: str,
    *,
    campaign_id: str,
    bench_commit: str,
    reason: str,
    warnings: tuple[str, ...],
) -> FolderReport:
    batch = ImportBatch(
        id=batch_id,
        kind="bench",
        relative_path=read.relative_path,
        file_sha256=read.file_sha256,
        status="failed",
        campaign_id=campaign_id,
        bench_commit=bench_commit,
        accepted=0,
        refused=read.lines,
        reasons=(reason,),
        warnings=warnings,
    )
    with session.transaction() as writer:
        writer.add_import_batch(batch)
    return FolderReport(
        folder=folder.name,
        status="failed",
        refused=read.lines,
        reasons=(reason,),
        warnings=warnings,
        batch_id=batch_id,
    )


def import_judgment_folder(
    source: BenchSource,
    session: MeasureSession,
    reader: MeasureReader,
    folder: JudgmentFolderRef,
    *,
    campaign_id: str,
    bench_commit: str,
    ancestry: CommitAncestry | None = None,
    replace: bool = False,
    retry_of: str | None = None,
) -> FolderReport:
    if folder.replay_index > 0:
        return FolderReport(folder=folder.name, status="skipped", warnings=(REPLAY_SKIPPED,))
    batch_id = new_id()
    read = source.read_judgment_folder(folder, import_batch_id=batch_id)
    decision = decide(
        reader,
        campaign_id=campaign_id,
        bench_commit=bench_commit,
        relative_path=read.relative_path,
        file_sha256=read.file_sha256,
        replace=replace,
    )
    if decision.action == "ignore":
        return FolderReport(folder=folder.name, status="ignored", message=decision.reason)
    if decision.action == "refuse":
        return FolderReport(folder=folder.name, status="refused", message=decision.reason)
    warnings = (
        *read.warnings,
        *_ancestry_warnings(read, ancestry, bench_commit),
        *(() if retry_of is None else (retry_warning(retry_of),)),
    )
    common = {"campaign_id": campaign_id, "bench_commit": bench_commit, "warnings": warnings}
    if read.failure is not None or read.manifest is None:
        reason = read.failure or "manifeste absent"
        return _failed(session, folder, read, batch_id, reason=reason, **common)

    batch = ImportBatch(
        id=batch_id,
        kind="bench",
        relative_path=read.relative_path,
        file_sha256=read.file_sha256,
        status="committed",
        campaign_id=campaign_id,
        bench_commit=bench_commit,
        accepted=len(read.verdicts),
        refused=len(read.refusals),
        reasons=read.refusals,
        warnings=warnings,
    )
    item_keys = dict.fromkeys(verdict.item_key for verdict in read.verdicts)
    batch = _with_warnings(batch, decision)
    try:
        with batch_transaction(session, batch, decision) as writer:
            writer.add_datasets([Dataset(id=campaign_id, kind="bench")])
            writer.add_judgment_manifest(read.manifest)
            writer.add_items(
                Item(dataset_id=campaign_id, item_key=key, import_batch_id=batch_id)
                for key in item_keys
            )
            writer.add_verdicts(read.verdicts)
    except MeasureConflictError as error:
        reason = f"écriture refusée par la base, lot annulé : {error}"
        return _failed(session, folder, read, batch_id, reason=reason, **common)
    return FolderReport(
        folder=folder.name,
        status="committed",
        accepted=batch.accepted,
        refused=batch.refused,
        reasons=batch.reasons,
        warnings=batch.warnings,
        batch_id=batch_id,
    )


def _with_warnings(batch: ImportBatch, decision: Decision) -> ImportBatch:
    extra = decision.warnings()
    return replace_fields(batch, warnings=(*batch.warnings, *extra)) if extra else batch


def import_bench_judgments(
    source: BenchSource,
    session: MeasureSession,
    reader: MeasureReader,
    *,
    campaign_id: str,
    bench_commit: str,
    ancestry: CommitAncestry | None = None,
    replace: bool = False,
) -> list[FolderReport]:
    """Importe chaque dossier de jugement de la campagne, dans l'ordre de ``source``."""
    return [
        import_judgment_folder(
            source,
            session,
            reader,
            folder,
            campaign_id=campaign_id,
            bench_commit=bench_commit,
            ancestry=ancestry,
            replace=replace,
        )
        for folder in source.judgment_folders()
    ]


def retry_judgment_batch(
    source: BenchSource,
    session: MeasureSession,
    reader: MeasureReader,
    batch_id: str,
    *,
    ancestry: CommitAncestry | None = None,
    replace: bool = False,
) -> FolderReport:
    """Rejoue le dossier d'un lot ``failed`` dans un nouveau lot ; l'ancien reste en
    historique. Lève ``RetryError`` si le lot ou son dossier est introuvable."""
    batch = batch_to_retry(reader, batch_id)
    folders = [ref for ref in source.judgment_folders() if ref.relative_path == batch.relative_path]
    if not folders:
        raise RetryError(f"Dossier du lot {batch_id} introuvable : {batch.relative_path}")
    assert batch.campaign_id is not None and batch.bench_commit is not None
    return import_judgment_folder(
        source,
        session,
        reader,
        folders[0],
        campaign_id=batch.campaign_id,
        bench_commit=batch.bench_commit,
        ancestry=ancestry,
        replace=replace,
        retry_of=batch_id,
    )

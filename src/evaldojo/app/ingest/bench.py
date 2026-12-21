"""Import des jugements d'une campagne du banc (CAP-8, AD-9, AD-19, AD-21).

Chaque dossier ``judgment-<juge>/``, rejeu compris, forme un lot et une transaction : le lot,
la campagne (``dataset``), le manifeste, les items nés des lignes, puis les verdicts. Un
rejeu (``<id>-replay``, ``<id>-replay-N``) est rangé sous son juge de base, à son rang, si sa
clé d'instrument égale celle de l'original importé au même ``bench_commit`` ; sinon il reste
un juge à part, avec un avertissement qui nomme les deux clés (AD-21, CAP-10) ; à la
relance, un rejeu resté à part que son original désormais importé rangerait est signalé, et
``--replace`` le range. Un juge qui a des rejeux, mais moins de 3 rangés sous lui, est
signalé comme écart au protocole, sans refus (AD-9). Un lot
refusé entier est enregistré ``failed`` avec son motif, sans aucune ligne ; les autres
dossiers continuent. Un dossier déjà importé sous ce ``bench_commit`` est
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
from evaldojo.domain.measure import Dataset, ImportBatch, InstrumentKey, Item
from evaldojo.domain.metrics.noise import MIN_REPLAYS
from evaldojo.ports.bench_source import (
    BenchSource,
    CommitAncestry,
    JudgmentFolderRead,
    JudgmentFolderRef,
)
from evaldojo.ports.measure_reader import MeasureReader
from evaldojo.ports.measure_store import MeasureConflictError, MeasureSession

NULL_CODE_COMMIT = "code_commit nul : ascendance non vérifiable"

FolderStatus = Literal["committed", "failed", "ignored", "refused"]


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


def key_text(key: InstrumentKey | None) -> str:
    """Clé d'instrument lisible dans un avertissement : ``(modèle, hash, rubrique)``."""
    return "aucune" if key is None else "(" + ", ".join(str(part) for part in key) + ")"


def replay_mismatch_warning(
    base: str, replay: InstrumentKey | None, original: InstrumentKey | None
) -> str:
    return (
        f"rejeu importé comme juge à part : clé d'instrument du rejeu {key_text(replay)} "
        f"différente de celle de l'original « {base} » {key_text(original)}"
    )


def replay_without_original_warning(
    base: str, bench_commit: str, replay: InstrumentKey | None
) -> str:
    # Original absent, refusé (lot failed) ou sans aucune ligne acceptée : aucune clé à
    # comparer dans les deux cas.
    return (
        f"rejeu importé comme juge à part : original « {base} » absent ou sans verdict "
        f"importé au commit {bench_commit} (clé d'instrument du rejeu {key_text(replay)}, "
        "clé de l'original : aucune)"
    )


def replay_left_apart_warning(base: str) -> str:
    return (
        f"rejeu resté juge à part alors que son original « {base} » est maintenant importé "
        "avec la même clé d'instrument : relancez avec --replace pour le ranger à son rang"
    )


def few_replays_warning(base: str, count: int) -> str:
    return (
        f"écart au protocole : « {base} » a moins de {MIN_REPLAYS} rejeux rangés à son rang "
        f"({count}), bruit de test-retest non mesuré"
    )


def protocol_checkpoints(folders: list[JudgmentFolderRef]) -> frozenset[str]:
    """Chemins des dossiers après lesquels compter les rejeux d'un juge de base : le dernier
    dossier (par rang) de chaque juge qui a au moins un dossier de rejeu.

    Décision d'Anaël : un juge sans aucun dossier de rejeu n'est pas un écart au protocole
    (la plupart des juges n'en ont pas) ; seul un juge qui a des rejeux, mais moins de 3
    rangés sous lui, l'est (AD-9). Le compte porte sur les rejeux effectivement rangés
    (même clé d'instrument que l'original), pas sur les dossiers : un rejeu mis à part ou
    refusé ne compte pas, comme pour ``test_retest_noise``.
    """
    last: dict[str, JudgmentFolderRef] = {}
    with_replays: set[str] = set()
    for ref in folders:
        group = ref.replay_of or ref.judge_id
        if ref.replay_of is not None:
            with_replays.add(group)
        if group not in last or ref.replay_index >= last[group].replay_index:
            last[group] = ref
    return frozenset(last[group].relative_path for group in with_replays)


def _protocol_warnings(
    folder: JudgmentFolderRef,
    reader: MeasureReader,
    *,
    campaign_id: str,
    bench_commit: str,
    ranked: bool,
) -> tuple[str, ...]:
    """Rejeux rangés sous le juge de base à ce commit, ce dossier compris : moins de 3,
    écart signalé sans refus (AD-9)."""
    base = folder.replay_of or folder.judge_id
    passes = reader.replay_passes(campaign_id, bench_commit, judge_id=base)
    ranks = set(passes) - {0}
    ranks.discard(folder.replay_index)  # ce dossier est seul à pouvoir occuper son rang
    if ranked:
        ranks.add(folder.replay_index)
    return (few_replays_warning(base, len(ranks)),) if len(ranks) < MIN_REPLAYS else ()


def _ranked(
    read: JudgmentFolderRead,
    folder: JudgmentFolderRef,
    reader: MeasureReader,
    *,
    campaign_id: str,
    bench_commit: str,
) -> tuple[JudgmentFolderRead, tuple[str, ...]]:
    """Range un rejeu sous son juge de base, à son rang, si les clés d'instrument sont
    égales ; sinon le laisse juge à part (identifiant entier, rang 0) et l'avertit."""
    base = folder.replay_of
    if folder.replay_index == 0 or base is None:
        return read, ()
    original = reader.original_instrument_key(campaign_id, bench_commit, base)
    if original is None:
        return read, (replay_without_original_warning(base, bench_commit, read.instrument_key),)
    if original != read.instrument_key:
        return read, (replay_mismatch_warning(base, read.instrument_key, original),)
    verdicts = tuple(
        replace_fields(verdict, judge_id=base, replay_index=folder.replay_index)
        for verdict in read.verdicts
    )
    return replace_fields(read, verdicts=verdicts), ()


def _left_apart(
    read: JudgmentFolderRead,
    folder: JudgmentFolderRef,
    reader: MeasureReader,
    *,
    campaign_id: str,
    bench_commit: str,
) -> bool:
    """Rejeu déjà importé (même sha256) comme juge à part, que l'original désormais importé
    à ce commit, de même clé d'instrument, rangerait à son rang (rejeu importé avant son
    original : original refusé puis repris, ou ajouté plus tard)."""
    base = folder.replay_of
    if folder.replay_index == 0 or base is None or read.failure is not None:
        return False
    if not read.verdicts or read.instrument_key is None:
        return False
    original = reader.original_instrument_key(campaign_id, bench_commit, base)
    if original != read.instrument_key:
        return False
    return folder.replay_index not in reader.replay_passes(campaign_id, bench_commit, judge_id=base)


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
    check_protocol: bool = False,
) -> FolderReport:
    """Importe un dossier. ``check_protocol`` : dernier dossier d'un juge qui a des rejeux
    (``protocol_checkpoints``), après lequel le compte des rejeux rangés est connu."""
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
    stay = {"campaign_id": campaign_id, "bench_commit": bench_commit}
    if decision.action == "ignore" and _left_apart(read, folder, reader, **stay):
        assert folder.replay_of is not None
        if not replace:
            return FolderReport(
                folder=folder.name,
                status="ignored",
                message=decision.reason,
                warnings=(replay_left_apart_warning(folder.replay_of),),
            )
        # --replace : le lot du rejeu mis à part est remplacé par le même contenu, rangé.
        *older, previous = reader.committed_batches(campaign_id, bench_commit, read.relative_path)
        decision = Decision(action="import", replaces=previous, replaces_older=tuple(older))
    if decision.action == "ignore":
        return FolderReport(folder=folder.name, status="ignored", message=decision.reason)
    if decision.action == "refuse":
        return FolderReport(folder=folder.name, status="refused", message=decision.reason)
    replay_warnings: tuple[str, ...] = ()
    if read.failure is None and read.manifest is not None:
        read, replay_warnings = _ranked(read, folder, reader, **stay)
    # Rangé : ses verdicts portent son rang (un rejeu sans verdict n'occupe aucun rang).
    ranked = folder.replay_index > 0 and bool(read.verdicts)
    ranked = ranked and read.verdicts[0].replay_index == folder.replay_index
    protocol = _protocol_warnings(folder, reader, **stay, ranked=ranked) if check_protocol else ()
    warnings = (
        *read.warnings,
        *replay_warnings,
        *protocol,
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
    """Importe chaque dossier de jugement de la campagne, dans l'ordre de ``source`` : un
    juge de base avant ses rejeux, ceux-ci par rang croissant (AD-9)."""
    folders = source.judgment_folders()
    checkpoints = protocol_checkpoints(folders)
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
            check_protocol=folder.relative_path in checkpoints,
        )
        for folder in folders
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
    every = source.judgment_folders()
    folders = [ref for ref in every if ref.relative_path == batch.relative_path]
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
        check_protocol=folders[0].relative_path in protocol_checkpoints(every),
    )

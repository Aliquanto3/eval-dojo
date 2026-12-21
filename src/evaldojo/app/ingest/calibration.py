"""Import des étiquettes et du rapport de calibration d'une campagne du banc (CAP-8, AD-9).

Après les dossiers de jugement : ``calibration/labels.jsonl`` en un lot, puis
``calibration-report.json`` en un autre, chacun en une transaction. Les items naissent des
lignes de jugement (AD-19) : une étiquette dont l'item manque est refusée avec son motif et
sera reprise à la commande suivante, une fois l'item présent. Les écarts au protocole de
validation du juge (30 étiquettes positives, 30 négatives, 3 annotateurs) sont signalés dans
le compte rendu et dans les avertissements du lot, sans rien refuser.

Réimport (AD-9, story 8.5) : ``calibration-report.json`` suit la règle générique de
``app.ingest.reimport`` (ignoré à sha256 égal, refusé s'il a changé sans ``--replace``,
remplacé avec). ``labels.jsonl`` est toujours relu, même à sha256 égal, pour reprendre les
lignes dont l'item manquait : les lignes dont la ``dedup_key`` existe déjà sont comptées
« déjà importées » (ni refusées ni réécrites), seules les nouvelles forment un nouveau lot.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from evaldojo.app.ingest.reimport import (
    Decision,
    batch_to_retry,
    batch_transaction,
    decide,
    retry_warning,
)
from evaldojo.domain.ids import new_id
from evaldojo.domain.import_batches import is_labels_path
from evaldojo.domain.measure import Annotator, CalibrationReport, ImportBatch
from evaldojo.ports.calibration_source import CalibrationSource, LabelLine, LabelsRead
from evaldojo.ports.measure_reader import MeasureReader
from evaldojo.ports.measure_store import MeasureConflictError, MeasureSession, MeasureWriter

# Seuils du protocole de validation du juge.
MIN_LABELS_PER_CLASS = 30
MIN_ANNOTATORS = 3
NO_ITEM_REASON = "item absent : aucune ligne de jugement importée pour cette key"
ABSENT_FILE = "fichier absent"
ALREADY_IMPORTED = "aucune nouvelle étiquette"

FileStatus = Literal["committed", "failed", "skipped", "ignored", "refused"]


@dataclass(frozen=True, kw_only=True)
class CalibrationFileReport:
    """Compte rendu d'un fichier de calibration."""

    file: str
    status: FileStatus
    accepted: int = 0
    refused: int = 0
    already_imported: int = 0
    other_campaign: int = 0
    to_label: int = 0
    reasons: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    batch_id: str | None = None
    message: str | None = None  # fichier ignoré ou refusé au réimport : pourquoi (8.5)


def protocol_warnings(positives: int, negatives: int, annotators: int) -> tuple[str, ...]:
    """Un avertissement par écart au protocole, dans l'ordre positives, négatives, annotateurs."""
    warnings = []
    if positives < MIN_LABELS_PER_CLASS:
        warnings.append(
            f"étiquettes positives : {positives} sur {MIN_LABELS_PER_CLASS} requises (protocole)"
        )
    if negatives < MIN_LABELS_PER_CLASS:
        warnings.append(
            f"étiquettes négatives : {negatives} sur {MIN_LABELS_PER_CLASS} requises (protocole)"
        )
    if annotators < MIN_ANNOTATORS:
        warnings.append(f"annotateurs : {annotators} sur {MIN_ANNOTATORS} requis (protocole)")
    return tuple(warnings)


def _failed(
    session: MeasureSession,
    *,
    file: str,
    relative_path: str,
    file_sha256: str,
    batch_id: str,
    campaign_id: str,
    bench_commit: str,
    refused: int,
    reason: str,
    warnings: tuple[str, ...] = (),
    other_campaign: int = 0,
    to_label: int = 0,
) -> CalibrationFileReport:
    batch = ImportBatch(
        id=batch_id,
        kind="bench",
        relative_path=relative_path,
        file_sha256=file_sha256,
        status="failed",
        campaign_id=campaign_id,
        bench_commit=bench_commit,
        accepted=0,
        refused=refused,
        reasons=(reason,),
        warnings=warnings,
    )
    with session.transaction() as writer:
        writer.add_import_batch(batch)
    return CalibrationFileReport(
        file=file,
        status="failed",
        refused=refused,
        other_campaign=other_campaign,
        to_label=to_label,
        reasons=(reason,),
        warnings=warnings,
        batch_id=batch_id,
    )


def _extra_warnings(decision: Decision, retry_of: str | None) -> tuple[str, ...]:
    retry = () if retry_of is None else (retry_warning(retry_of),)
    return (*retry, *decision.warnings())


def _skipped(decision: Decision, file: str) -> CalibrationFileReport | None:
    if decision.action == "refuse":
        return CalibrationFileReport(file=file, status="refused", message=decision.reason)
    return None


@dataclass(frozen=True)
class _LabelPlan:
    new: list[LabelLine]
    already: int
    refusals: tuple[str, ...]
    protocol: tuple[str, ...]


def _plan_labels(
    writer: MeasureWriter,
    read: LabelsRead,
    campaign_id: str,
    bench_commit: str,
    replaced: tuple[ImportBatch, ...],
) -> _LabelPlan:
    """Étiquettes à écrire. Les lignes des lots remplacés (tous les lots ``committed`` du
    chemin sous ce commit) vont être supprimées : elles ne comptent ni comme déjà importées ni
    dans les totaux du protocole, qui ne portent que sur ce ``bench_commit``."""
    present = writer.existing_item_keys(campaign_id, [line.label.item_key for line in read.labels])
    kept = [line for line in read.labels if line.label.item_key in present]
    no_item = [
        (line.line, NO_ITEM_REASON) for line in read.labels if line.label.item_key not in present
    ]
    refusals = tuple(
        f"ligne {number} : {reason}" for number, reason in sorted((*read.refusals, *no_item))
    )
    known = (
        frozenset()
        if replaced
        else writer.existing_label_keys([line.label.dedup_key for line in kept])
    )
    new = [line for line in kept if line.label.dedup_key not in known]
    before = writer.label_summary(
        campaign_id, bench_commit, excluding_batches=[batch.id for batch in replaced]
    )
    authors = before.authors | {line.label.author for line in new}
    protocol = protocol_warnings(
        before.positives + sum(line.label.value == "true" for line in new),
        before.negatives + sum(line.label.value == "false" for line in new),
        len(authors),
    )
    return _LabelPlan(new=new, already=len(kept) - len(new), refusals=refusals, protocol=protocol)


def import_labels(
    source: CalibrationSource,
    session: MeasureSession,
    reader: MeasureReader,
    *,
    campaign_id: str,
    bench_commit: str,
    replace: bool = False,
    retry_of: str | None = None,
) -> CalibrationFileReport:
    batch_id = new_id()
    read = source.read_labels(import_batch_id=batch_id)
    file = read.relative_path
    if read.absent:
        return CalibrationFileReport(file=file, status="skipped", warnings=(ABSENT_FILE,))
    decision = decide(
        reader,
        campaign_id=campaign_id,
        bench_commit=bench_commit,
        relative_path=file,
        file_sha256=read.file_sha256,
        replace=replace,
    )
    if (refused := _skipped(decision, file)) is not None:
        return refused
    # Même sha256 : le fichier est relu quand même (AD-9), sans rien supprimer.
    seen_before = decision.action == "ignore"
    if seen_before:
        decision = Decision(action="import")
    common = {
        "file": file,
        "relative_path": file,
        "file_sha256": read.file_sha256,
        "batch_id": batch_id,
        "campaign_id": campaign_id,
        "bench_commit": bench_commit,
        "other_campaign": read.other_campaign,
        "to_label": read.to_label,
        "warnings": _extra_warnings(decision, retry_of),
    }
    if read.failure is not None:
        return _failed(session, refused=read.lines, reason=read.failure, **common)
    try:
        with session.transaction() as writer:
            plan = _plan_labels(writer, read, campaign_id, bench_commit, decision.replaced())
        if seen_before and not plan.new:
            return CalibrationFileReport(
                file=file,
                status="ignored",
                already_imported=plan.already,
                refused=len(plan.refusals),
                other_campaign=read.other_campaign,
                to_label=read.to_label,
                reasons=plan.refusals,
                warnings=plan.protocol,
                message=ALREADY_IMPORTED,
            )
        return _write_labels(session, read, plan, decision, common)
    except MeasureConflictError as error:
        reason = f"écriture refusée par la base, lot annulé : {error}"
        return _failed(session, refused=read.lines, reason=reason, **common)


def _write_labels(
    session: MeasureSession,
    read: LabelsRead,
    plan: _LabelPlan,
    decision: Decision,
    common: dict,
) -> CalibrationFileReport:
    batch = ImportBatch(
        id=common["batch_id"],
        kind="bench",
        relative_path=read.relative_path,
        file_sha256=read.file_sha256,
        status="committed",
        campaign_id=common["campaign_id"],
        bench_commit=common["bench_commit"],
        accepted=len(plan.new),
        refused=len(plan.refusals),
        reasons=plan.refusals,
        warnings=(*common["warnings"], *plan.protocol),
    )
    with batch_transaction(session, batch, decision) as writer:
        writer.add_annotators(
            Annotator(id=author) for author in sorted({line.label.author for line in plan.new})
        )
        writer.add_labels(line.label for line in plan.new)
    return CalibrationFileReport(
        file=read.relative_path,
        status="committed",
        accepted=batch.accepted,
        refused=batch.refused,
        already_imported=plan.already,
        other_campaign=read.other_campaign,
        to_label=read.to_label,
        reasons=batch.reasons,
        warnings=batch.warnings,
        batch_id=batch.id,
    )


def import_calibration_report(
    source: CalibrationSource,
    session: MeasureSession,
    reader: MeasureReader,
    *,
    campaign_id: str,
    bench_commit: str,
    replace: bool = False,
    retry_of: str | None = None,
) -> CalibrationFileReport:
    batch_id = new_id()
    read = source.read_calibration_report()
    file = read.relative_path
    if read.absent:
        return CalibrationFileReport(file=file, status="skipped", warnings=(ABSENT_FILE,))
    decision = decide(
        reader,
        campaign_id=campaign_id,
        bench_commit=bench_commit,
        relative_path=file,
        file_sha256=read.file_sha256,
        replace=replace,
    )
    if decision.action == "ignore":
        return CalibrationFileReport(file=file, status="ignored", message=decision.reason)
    if (refused := _skipped(decision, file)) is not None:
        return refused
    warnings = _extra_warnings(decision, retry_of)
    common = {
        "file": file,
        "relative_path": file,
        "file_sha256": read.file_sha256,
        "batch_id": batch_id,
        "campaign_id": campaign_id,
        "bench_commit": bench_commit,
        "refused": 1,
        "warnings": warnings,
    }
    if read.failure is not None or read.report is None:
        return _failed(session, reason=read.failure or "rapport vide", **common)
    batch = ImportBatch(
        id=batch_id,
        kind="bench",
        relative_path=file,
        file_sha256=read.file_sha256,
        status="committed",
        campaign_id=campaign_id,
        bench_commit=bench_commit,
        accepted=1,
        warnings=warnings,
    )
    try:
        with batch_transaction(session, batch, decision) as writer:
            writer.add_calibration_report(
                CalibrationReport(
                    campaign_id=campaign_id,
                    bench_commit=bench_commit,
                    import_batch_id=batch_id,
                    report=read.report,
                )
            )
    except MeasureConflictError as error:
        reason = f"écriture refusée par la base, lot annulé : {error}"
        return _failed(session, reason=reason, **common)
    return CalibrationFileReport(
        file=file, status="committed", accepted=1, warnings=warnings, batch_id=batch_id
    )


def import_bench_calibration(
    source: CalibrationSource,
    session: MeasureSession,
    reader: MeasureReader,
    *,
    campaign_id: str,
    bench_commit: str,
    replace: bool = False,
) -> list[CalibrationFileReport]:
    """Étiquettes puis rapport de calibration de la campagne, un lot chacun (AD-9)."""
    options = {"campaign_id": campaign_id, "bench_commit": bench_commit, "replace": replace}
    return [
        import_labels(source, session, reader, **options),
        import_calibration_report(source, session, reader, **options),
    ]


def retry_calibration_batch(
    source: CalibrationSource,
    session: MeasureSession,
    reader: MeasureReader,
    batch_id: str,
    *,
    replace: bool = False,
) -> CalibrationFileReport:
    """Rejoue le fichier d'un lot ``failed`` d'étiquettes ou de rapport dans un nouveau lot."""
    batch = batch_to_retry(reader, batch_id)
    assert batch.campaign_id is not None and batch.bench_commit is not None
    options = {
        "campaign_id": batch.campaign_id,
        "bench_commit": batch.bench_commit,
        "replace": replace,
        "retry_of": batch_id,
    }
    if is_labels_path(batch.relative_path):
        return import_labels(source, session, reader, **options)
    return import_calibration_report(source, session, reader, **options)

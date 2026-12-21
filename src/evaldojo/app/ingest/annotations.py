"""Import d'un tableur d'annotations ``ed.annotation/1`` (FR8.6, AD-6, AD-9, AD-19).

Le fichier forme un lot (``kind = annotation``, ``dataset_id``, ``relative_path`` = nom du
fichier) et une transaction : le lot, un ``annotator`` par pseudonyme, puis les annotations.
Le ``dataset`` est toujours déclaré (``--dataset``), jamais déduit, et doit exister : les
items naissent de l'import du banc (AD-19), jamais d'un tableur ; une ligne dont l'item manque
est refusée avec son motif. Un fichier refusé entier (en-têtes, illisible, ``dataset`` inconnu,
aucune ligne valide) est enregistré ``failed`` avec son motif, sans ligne.

Annotateur déjà présent dans ``label`` (AD-6) : « un couple (item, auteur) présent dans les deux
tables compte une fois ». Choix : l'annotation du tableur est stockée (elle porte la critique,
la grille et le ``blind`` que ``label`` ignore) et c'est le lecteur d'accord entre humains qui
dédoublonne par ``(item, auteur)`` sur ``label`` et ``annotation`` du même ``dataset_id`` ;
aucun double compte n'est écrit en base, aucune valeur n'est perdue. L'import garantit l'autre
moitié de la règle : une valeur différente de celle de ``label`` pour le même auteur et le même
item est refusée pour incohérence, la même valeur est acceptée et signalée dans les avertissements
du lot. Le pseudonyme est comparé tel quel à ``label.author``. Si l'auteur a étiqueté l'item
sous plusieurs ``bench_commit`` avec des valeurs différentes, la référence est l'étiquette du
``bench_commit`` importé en dernier (date d'import d'un commit : son plus ancien lot
``committed``, comme AD-7) : c'est l'état actuel du banc ; l'annotation de même valeur est
acceptée avec un avertissement qui nomme ce commit, une autre valeur est refusée.

Réimport (AD-9) : ``decide_annotations`` ; le lot est désigné par ``(dataset_id, nom du
fichier)``. Même sha256 : ignoré ; autre sha256 : refusé sans ``--replace``, remplacé avec.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from evaldojo.app.ingest.reimport import batch_transaction, decide_annotations
from evaldojo.domain.ids import new_id
from evaldojo.domain.measure import Annotator, ImportBatch
from evaldojo.ports.annotation_source import AnnotationLine, AnnotationSource, AnnotationsRead
from evaldojo.ports.measure_reader import MeasureReader
from evaldojo.ports.measure_store import (
    BenchLabelValue,
    MeasureConflictError,
    MeasureSession,
    MeasureWriter,
)

NO_ITEM_REASON = "item absent : aucun item de ce dataset n'a cet item_id"
DUPLICATE_REASON = "doublon : même item, même annotateur, même rubric_version"
NO_VALID_ROW = "aucune ligne valide dans le fichier"

AnnotationStatus = Literal["committed", "failed", "ignored", "refused"]


@dataclass(frozen=True, kw_only=True)
class AnnotationFileReport:
    """Compte rendu d'un tableur."""

    file: str
    status: AnnotationStatus
    accepted: int = 0
    refused: int = 0
    reasons: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    batch_id: str | None = None
    message: str | None = None  # fichier ignoré ou refusé au réimport : pourquoi


@dataclass(frozen=True)
class _Plan:
    accepted: list[AnnotationLine]
    refusals: tuple[str, ...]
    warnings: tuple[str, ...]
    unknown_dataset: bool = False


def inconsistency_reason(author: str, bench: BenchLabelValue, value: str) -> str:
    return (
        f"incohérence avec le banc : {author} a déjà étiqueté cet item {bench.value} dans label "
        f"(bench_commit {bench.bench_commit}), pas {value}"
    )


def _plan(
    writer: MeasureWriter, read: AnnotationsRead, dataset_id: str, replaced_ids: list[str]
) -> _Plan:
    kind = writer.dataset_kind(dataset_id)
    if kind is None:
        return _Plan([], (), (), unknown_dataset=True)
    warnings = []
    if kind != "bench":
        warnings.append(f"le dataset {dataset_id} est de kind {kind}, pas du banc")
    lines = read.annotations
    present = writer.existing_item_keys(dataset_id, [line.annotation.item_key for line in lines])
    stored = writer.existing_annotation_keys(
        [line.annotation.dedup_key for line in lines], excluding_batches=replaced_ids
    )
    labelled = writer.label_values(dataset_id, [line.annotation.item_key for line in lines])
    refusals = list(read.refusals)
    accepted: list[AnnotationLine] = []
    seen: set[str] = set()
    counted_once = 0
    for line in lines:
        annotation = line.annotation
        key = annotation.dedup_key
        known = labelled.get((annotation.item_key, annotation.annotator_id), ())
        current = known[-1] if known else None
        if annotation.item_key not in present:
            refusals.append((line.line, NO_ITEM_REASON))
        elif current is not None and current.value != annotation.value:
            reason = inconsistency_reason(annotation.annotator_id, current, annotation.value)
            refusals.append((line.line, reason))
        elif key in stored or key in seen:
            refusals.append((line.line, DUPLICATE_REASON))
        else:
            seen.add(key)
            accepted.append(line)
            if current is not None:
                counted_once += 1
                if any(bench.value != current.value for bench in known):
                    warnings.append(
                        f"ligne {line.line} : {annotation.annotator_id} a changé d'étiquette "
                        f"dans label entre bench_commit ; comparée à celle du dernier importé "
                        f"({current.bench_commit}, {current.value})"
                    )
    if counted_once:
        warnings.append(
            f"{counted_once} annotation(s) de même valeur que l'étiquette du banc du même "
            "auteur pour le même item : stockées, comptées une fois par le lecteur (AD-6)"
        )
    ordered = tuple(f"ligne {number} : {reason}" for number, reason in sorted(refusals))
    return _Plan(accepted, ordered, tuple(warnings))


def _failed(
    session: MeasureSession,
    *,
    dataset_id: str,
    read: AnnotationsRead,
    batch_id: str,
    refused: int,
    reasons: tuple[str, ...],
    warnings: tuple[str, ...] = (),
) -> AnnotationFileReport:
    batch = ImportBatch(
        id=batch_id,
        kind="annotation",
        relative_path=read.relative_path,
        file_sha256=read.file_sha256,
        status="failed",
        dataset_id=dataset_id,
        accepted=0,
        refused=refused,
        reasons=reasons,
        warnings=warnings,
    )
    with session.transaction() as writer:
        writer.add_import_batch(batch)
    return AnnotationFileReport(
        file=read.relative_path,
        status="failed",
        refused=refused,
        reasons=reasons,
        warnings=warnings,
        batch_id=batch_id,
    )


def import_annotations(
    source: AnnotationSource,
    session: MeasureSession,
    reader: MeasureReader,
    *,
    dataset_id: str,
    replace: bool = False,
) -> AnnotationFileReport:
    batch_id = new_id()
    read = source.read_annotations(import_batch_id=batch_id)
    file = read.relative_path
    decision = decide_annotations(
        reader,
        dataset_id=dataset_id,
        relative_path=file,
        file_sha256=read.file_sha256,
        replace=replace,
    )
    if decision.action != "import":
        status: AnnotationStatus = "ignored" if decision.action == "ignore" else "refused"
        return AnnotationFileReport(file=file, status=status, message=decision.reason)
    warnings = decision.warnings()
    failed = {"dataset_id": dataset_id, "read": read, "batch_id": batch_id, "warnings": warnings}
    if read.failure is not None:
        return _failed(session, refused=read.lines, reasons=(read.failure,), **failed)
    replaced_ids = [batch.id for batch in decision.replaced()]
    try:
        with session.transaction() as writer:
            plan = _plan(writer, read, dataset_id, replaced_ids)
        if plan.unknown_dataset:
            reason = f"dataset inconnu : {dataset_id} (importez d'abord ses items, import bench)"
            return _failed(session, refused=read.lines, reasons=(reason,), **failed)
        if not plan.accepted:
            reasons = plan.refusals or (NO_VALID_ROW,)
            return _failed(
                session,
                refused=read.lines,
                reasons=reasons,
                **{**failed, "warnings": (*warnings, *plan.warnings)},
            )
        batch = ImportBatch(
            id=batch_id,
            kind="annotation",
            relative_path=file,
            file_sha256=read.file_sha256,
            status="committed",
            dataset_id=dataset_id,
            accepted=len(plan.accepted),
            refused=len(plan.refusals),
            reasons=plan.refusals,
            warnings=(*warnings, *plan.warnings),
        )
        with batch_transaction(session, batch, decision) as writer:
            authors = {line.annotation.annotator_id for line in plan.accepted}
            writer.add_annotators(Annotator(id=author) for author in sorted(authors))
            writer.add_annotations(line.annotation for line in plan.accepted)
    except MeasureConflictError as error:
        reason = f"écriture refusée par la base, lot annulé : {error}"
        return _failed(session, refused=read.lines, reasons=(reason,), **failed)
    return AnnotationFileReport(
        file=file,
        status="committed",
        accepted=batch.accepted,
        refused=batch.refused,
        reasons=batch.reasons,
        warnings=batch.warnings,
        batch_id=batch_id,
    )

"""Port d'écriture des données de mesure, appelé par ``app.ingest`` seul (AD-6).

Ces méthodes écrivent les neuf tables de mesure ; un test d'architecture refuse tout appel
hors de ``evaldojo.app.ingest``. Elles n'ouvrent ni ne valident de transaction : l'appelant
en tient une par fichier importé (AD-9), ouverte par ``MeasureSession.transaction``.
"""

from __future__ import annotations

from collections.abc import Collection, Iterable
from contextlib import AbstractContextManager
from dataclasses import dataclass
from typing import Protocol

from evaldojo.domain.measure import (
    Annotation,
    Annotator,
    CalibrationReport,
    Dataset,
    ImportBatch,
    Item,
    JudgmentManifest,
    Label,
    Verdict,
)


@dataclass(frozen=True)
class LabelSummary:
    """Étiquettes d'un ``dataset`` : vraies, fausses (``undecidable`` exclu), auteurs."""

    positives: int = 0
    negatives: int = 0
    authors: frozenset[str] = frozenset()


@dataclass(frozen=True)
class BenchLabelValue:
    """Valeur d'une étiquette du banc (``label``) sous un ``bench_commit``."""

    bench_commit: str
    value: str


class MeasureWriter(Protocol):
    def add_datasets(self, datasets: Iterable[Dataset]) -> None: ...

    def add_items(self, items: Iterable[Item]) -> None: ...

    def add_annotators(self, annotators: Iterable[Annotator]) -> None:
        """Ligne d'identité : un pseudonyme déjà présent est gardé tel quel."""
        ...

    def add_import_batch(self, batch: ImportBatch) -> None: ...

    def add_judgment_manifest(self, manifest: JudgmentManifest) -> None: ...

    def add_verdicts(self, verdicts: Iterable[Verdict]) -> None: ...

    def add_labels(self, labels: Iterable[Label]) -> None: ...

    def add_annotations(self, annotations: Iterable[Annotation]) -> None: ...

    def add_calibration_report(self, report: CalibrationReport) -> None: ...

    def delete_batch(self, batch_id: str, *, successor_id: str) -> None:
        """``--replace`` seul (AD-9) : supprime les lignes du lot ``batch_id`` et le lot,
        dans la transaction qui écrit son successeur, déjà ajouté ; les items nés du lot
        sont rattachés à ``successor_id``. Lève ``MeasureConflictError`` si le lot n'existe
        plus."""
        ...

    def existing_item_keys(self, dataset_id: str, keys: Collection[str]) -> frozenset[str]:
        """Parmi ``keys``, celles qui sont un item de ``dataset_id`` (lecture, sans écriture)."""
        ...

    def existing_label_keys(self, dedup_keys: Collection[str]) -> frozenset[str]:
        """Parmi ``dedup_keys``, celles d'une étiquette déjà stockée (lecture)."""
        ...

    def dataset_kind(self, dataset_id: str) -> str | None:
        """Le ``kind`` du ``dataset``, ou ``None`` s'il n'existe pas (lecture)."""
        ...

    def existing_annotation_keys(
        self, dedup_keys: Collection[str], *, excluding_batches: Collection[str] = ()
    ) -> frozenset[str]:
        """Parmi ``dedup_keys``, celles d'une annotation déjà stockée, hors celles des lots
        ``excluding_batches`` (lecture)."""
        ...

    def label_values(
        self, dataset_id: str, item_keys: Collection[str]
    ) -> dict[tuple[str, str], tuple[BenchLabelValue, ...]]:
        """Étiquettes de ``label`` (banc) par ``(item_key, author)`` pour ces items (lecture),
        une par ``bench_commit``, du commit importé le plus tôt au dernier importé (date d'import
        d'un commit : son plus ancien lot ``committed``, comme AD-7)."""
        ...

    def label_summary(
        self, dataset_id: str, bench_commit: str, *, excluding_batches: Collection[str] = ()
    ) -> LabelSummary:
        """Étiquettes déjà stockées de ``dataset_id`` sous ``bench_commit`` (une étiquette est
        rattachée au commit importé), hors celles des lots ``excluding_batches``
        (lecture, sans écriture)."""
        ...


class MeasureConflictError(RuntimeError):
    """La base refuse l'écriture (contrainte violée) ; la transaction est annulée."""


class MeasureSession(Protocol):
    def transaction(self) -> AbstractContextManager[MeasureWriter]:
        """Une transaction : validée à la sortie normale du bloc, annulée sur exception.

        Une contrainte violée lève ``MeasureConflictError`` après annulation.
        """
        ...

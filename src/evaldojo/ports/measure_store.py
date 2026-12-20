"""Port d'écriture des données de mesure, appelé par ``app.ingest`` seul (AD-6).

Ces méthodes écrivent les neuf tables de mesure ; un test d'architecture refuse tout appel
hors de ``evaldojo.app.ingest``. Elles n'ouvrent ni ne valident de transaction : l'appelant
en tient une par fichier importé (AD-9).
"""

from __future__ import annotations

from collections.abc import Iterable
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


class MeasureWriter(Protocol):
    def add_datasets(self, datasets: Iterable[Dataset]) -> None: ...

    def add_items(self, items: Iterable[Item]) -> None: ...

    def add_annotators(self, annotators: Iterable[Annotator]) -> None: ...

    def add_import_batch(self, batch: ImportBatch) -> None: ...

    def add_judgment_manifest(self, manifest: JudgmentManifest) -> None: ...

    def add_verdicts(self, verdicts: Iterable[Verdict]) -> None: ...

    def add_labels(self, labels: Iterable[Label]) -> None: ...

    def add_annotations(self, annotations: Iterable[Annotation]) -> None: ...

    def add_calibration_report(self, report: CalibrationReport) -> None: ...

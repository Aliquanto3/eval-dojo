"""Dépôt d'écriture des données de mesure, implémentation SQL de ``MeasureWriter`` (AD-6).

Seul ``app.ingest`` en appelle les méthodes (test d'architecture). Le dépôt n'ouvre ni ne
valide de transaction : il écrit dans la connexion reçue, que l'appelant valide ou annule.
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from dataclasses import fields
from typing import Any

from sqlalchemy import Connection, Table, insert

from evaldojo.adapters.db import schema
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


def _row(record: Any) -> dict[str, Any]:
    row = {field.name: getattr(record, field.name) for field in fields(record)}
    if isinstance(record, Verdict | Label | Annotation):
        row["dedup_key"] = record.dedup_key
    return row


class SqlMeasureWriter:
    def __init__(self, connection: Connection) -> None:
        self._connection = connection

    def _insert(self, table: Table, records: Iterable[object]) -> None:
        rows = [_row(record) for record in records]
        if rows:
            self._connection.execute(insert(table), rows)

    def add_datasets(self, datasets: Iterable[Dataset]) -> None:
        self._insert(schema.dataset, datasets)

    def add_items(self, items: Iterable[Item]) -> None:
        self._insert(schema.item, items)

    def add_annotators(self, annotators: Iterable[Annotator]) -> None:
        self._insert(schema.annotator, annotators)

    def add_import_batch(self, batch: ImportBatch) -> None:
        row = _row(batch)
        row["reasons"] = json.dumps(list(batch.reasons), ensure_ascii=False)
        row["warnings"] = json.dumps(list(batch.warnings), ensure_ascii=False)
        self._connection.execute(insert(schema.import_batch), [row])

    def add_judgment_manifest(self, manifest: JudgmentManifest) -> None:
        self._insert(schema.judgment_manifest, [manifest])

    def add_verdicts(self, verdicts: Iterable[Verdict]) -> None:
        self._insert(schema.verdict, verdicts)

    def add_labels(self, labels: Iterable[Label]) -> None:
        self._insert(schema.label, labels)

    def add_annotations(self, annotations: Iterable[Annotation]) -> None:
        self._insert(schema.annotation, annotations)

    def add_calibration_report(self, report: CalibrationReport) -> None:
        self._insert(schema.calibration_report, [report])

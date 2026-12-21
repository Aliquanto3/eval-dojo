"""Dépôt d'écriture des données de mesure, implémentation SQL de ``MeasureWriter`` (AD-6).

Seul ``app.ingest`` en appelle les méthodes (test d'architecture). Le dépôt n'ouvre ni ne
valide de transaction : il écrit dans la connexion reçue, que l'appelant valide ou annule ;
``SqlMeasureSession.transaction`` en ouvre une par lot. ``dataset``, ``item`` et ``annotator``
sont des lignes d'identité : une ligne déjà présente est gardée telle quelle (plusieurs juges
d'une campagne jugent les mêmes items, AD-19).
"""

from __future__ import annotations

import json
from collections.abc import Collection, Iterable, Iterator
from contextlib import contextmanager
from dataclasses import fields
from typing import Any

from sqlalchemy import Connection, Engine, Table, delete, func, insert, select, update
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.exc import IntegrityError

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
from evaldojo.ports.measure_store import BenchLabelValue, LabelSummary, MeasureConflictError

_KEY_CHUNK = 500  # bien sous la limite de variables liées de SQLite


def _row(record: Any) -> dict[str, Any]:
    row = {field.name: getattr(record, field.name) for field in fields(record)}
    if isinstance(record, Verdict | Label | Annotation):
        row["dedup_key"] = record.dedup_key
    return row


# Lignes d'un lot, dans l'ordre de suppression (verdict avant son manifeste).
_BATCH_ROWS = (
    schema.verdict,
    schema.label,
    schema.annotation,
    schema.calibration_report,
    schema.judgment_manifest,
)


class SqlMeasureWriter:
    def __init__(self, connection: Connection) -> None:
        self._connection = connection

    def _insert(self, table: Table, records: Iterable[object]) -> None:
        rows = [_row(record) for record in records]
        if rows:
            self._connection.execute(insert(table), rows)

    def _insert_missing(self, table: Table, records: Iterable[object]) -> None:
        rows = [_row(record) for record in records]
        if rows:
            self._connection.execute(sqlite_insert(table).on_conflict_do_nothing(), rows)

    def add_datasets(self, datasets: Iterable[Dataset]) -> None:
        self._insert_missing(schema.dataset, datasets)

    def add_items(self, items: Iterable[Item]) -> None:
        self._insert_missing(schema.item, items)

    def add_annotators(self, annotators: Iterable[Annotator]) -> None:
        self._insert_missing(schema.annotator, annotators)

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

    def delete_batch(self, batch_id: str, *, successor_id: str) -> None:
        """Seule suppression du code (``--replace``, AD-9 ; test d'architecture)."""
        execute = self._connection.execute
        execute(
            update(schema.item)
            .where(schema.item.c.import_batch_id == batch_id)
            .values(import_batch_id=successor_id)
        )
        for table in _BATCH_ROWS:
            execute(delete(table).where(table.c.import_batch_id == batch_id))
        removed = execute(delete(schema.import_batch).where(schema.import_batch.c.id == batch_id))
        if removed.rowcount != 1:
            raise MeasureConflictError(f"lot à remplacer introuvable : {batch_id}")

    def existing_item_keys(self, dataset_id: str, keys: Collection[str]) -> frozenset[str]:
        found: set[str] = set()
        wanted = sorted(set(keys))
        for start in range(0, len(wanted), _KEY_CHUNK):
            chunk = wanted[start : start + _KEY_CHUNK]
            query = select(schema.item.c.item_key).where(
                schema.item.c.dataset_id == dataset_id, schema.item.c.item_key.in_(chunk)
            )
            found.update(self._connection.execute(query).scalars())
        return frozenset(found)

    def existing_label_keys(self, dedup_keys: Collection[str]) -> frozenset[str]:
        found: set[str] = set()
        wanted = sorted(set(dedup_keys))
        for start in range(0, len(wanted), _KEY_CHUNK):
            chunk = wanted[start : start + _KEY_CHUNK]
            query = select(schema.label.c.dedup_key).where(schema.label.c.dedup_key.in_(chunk))
            found.update(self._connection.execute(query).scalars())
        return frozenset(found)

    def dataset_kind(self, dataset_id: str) -> str | None:
        query = select(schema.dataset.c.kind).where(schema.dataset.c.id == dataset_id)
        return self._connection.execute(query).scalar_one_or_none()

    def existing_annotation_keys(
        self, dedup_keys: Collection[str], *, excluding_batches: Collection[str] = ()
    ) -> frozenset[str]:
        annotation = schema.annotation
        found: set[str] = set()
        wanted = sorted(set(dedup_keys))
        for start in range(0, len(wanted), _KEY_CHUNK):
            chunk = wanted[start : start + _KEY_CHUNK]
            query = select(annotation.c.dedup_key).where(annotation.c.dedup_key.in_(chunk))
            if excluding_batches:
                query = query.where(
                    annotation.c.import_batch_id.is_(None)
                    | annotation.c.import_batch_id.not_in(sorted(excluding_batches))
                )
            found.update(self._connection.execute(query).scalars())
        return frozenset(found)

    def label_values(
        self, dataset_id: str, item_keys: Collection[str]
    ) -> dict[tuple[str, str], tuple[BenchLabelValue, ...]]:
        label = schema.label
        batch = schema.import_batch
        imported = (
            select(batch.c.bench_commit, func.min(batch.c.created_at).label("imported_at"))
            .where(batch.c.status == "committed", batch.c.bench_commit.is_not(None))
            .group_by(batch.c.bench_commit)
            .subquery()
        )
        found: dict[tuple[str, str], list[tuple[Any, str, str]]] = {}
        wanted = sorted(set(item_keys))
        for start in range(0, len(wanted), _KEY_CHUNK):
            chunk = wanted[start : start + _KEY_CHUNK]
            query = (
                select(
                    label.c.item_key,
                    label.c.author,
                    label.c.value,
                    label.c.bench_commit,
                    imported.c.imported_at,
                )
                .join(imported, imported.c.bench_commit == label.c.bench_commit)
                .where(label.c.dataset_id == dataset_id, label.c.item_key.in_(chunk))
            )
            for item_key, author, value, commit, imported_at in self._connection.execute(query):
                found.setdefault((item_key, author), []).append((imported_at, commit, value))
        return {
            pair: tuple(
                BenchLabelValue(bench_commit=commit, value=value)
                for _, commit, value in sorted(labels)
            )
            for pair, labels in found.items()
        }

    def label_summary(
        self, dataset_id: str, bench_commit: str, *, excluding_batches: Collection[str] = ()
    ) -> LabelSummary:
        label = schema.label
        where = [label.c.dataset_id == dataset_id, label.c.bench_commit == bench_commit]
        if excluding_batches:
            where.append(label.c.import_batch_id.not_in(sorted(excluding_batches)))
        grouped = self._connection.execute(
            select(label.c.value, func.count()).where(*where).group_by(label.c.value)
        ).all()
        counts = {value: count for value, count in grouped}
        authors = self._connection.execute(
            select(label.c.author).where(*where).distinct()
        ).scalars()
        return LabelSummary(
            positives=counts.get("true", 0),
            negatives=counts.get("false", 0),
            authors=frozenset(authors),
        )


class SqlMeasureSession:
    """``MeasureSession`` : une transaction SQLite par lot, annulée sur toute exception."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    @contextmanager
    def transaction(self) -> Iterator[SqlMeasureWriter]:
        try:
            with self._engine.begin() as connection:
                yield SqlMeasureWriter(connection)
        except IntegrityError as error:
            raise MeasureConflictError(str(error.orig)) from error

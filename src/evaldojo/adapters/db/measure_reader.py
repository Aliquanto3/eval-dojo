"""Lecture des lots d'import, implémentation SQL de ``MeasureReader`` (AD-7, AD-9).

Lecture seule : chaque appel ouvre puis referme sa connexion.
"""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy import Engine, select

from evaldojo.adapters.db import schema
from evaldojo.domain.import_batches import CompleteCommit, latest_complete
from evaldojo.domain.measure import ImportBatch

_BATCH = schema.import_batch


def _batch(row: Any) -> ImportBatch:
    values = dict(row._mapping)
    values["reasons"] = tuple(json.loads(values["reasons"]))
    values["warnings"] = tuple(json.loads(values["warnings"]))
    return ImportBatch(**values)


class SqlMeasureReader:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def _batches(self, *conditions: Any) -> list[ImportBatch]:
        query = select(_BATCH).where(*conditions).order_by(_BATCH.c.created_at, _BATCH.c.id)
        with self._engine.connect() as connection:
            return [_batch(row) for row in connection.execute(query)]

    def import_batch(self, batch_id: str) -> ImportBatch | None:
        found = self._batches(_BATCH.c.id == batch_id)
        return found[0] if found else None

    def committed_batch(
        self, campaign_id: str, bench_commit: str, relative_path: str
    ) -> ImportBatch | None:
        found = self.committed_batches(campaign_id, bench_commit, relative_path)
        return found[-1] if found else None

    def committed_batches(
        self, campaign_id: str, bench_commit: str, relative_path: str
    ) -> list[ImportBatch]:
        return self._batches(
            _BATCH.c.campaign_id == campaign_id,
            _BATCH.c.bench_commit == bench_commit,
            _BATCH.c.relative_path == relative_path,
            _BATCH.c.status == "committed",
        )

    def committed_annotation_batches(
        self, dataset_id: str, relative_path: str
    ) -> list[ImportBatch]:
        return self._batches(
            _BATCH.c.kind == "annotation",
            _BATCH.c.dataset_id == dataset_id,
            _BATCH.c.relative_path == relative_path,
            _BATCH.c.status == "committed",
        )

    def latest_complete_commit(self, campaign_id: str) -> CompleteCommit | None:
        """Dernier ``bench_commit`` où la campagne est complète, et sa date d'import."""
        return latest_complete(self._batches(_BATCH.c.campaign_id == campaign_id))

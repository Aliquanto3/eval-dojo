"""Lecture des lots d'import, implémentation SQL de ``MeasureReader`` (AD-7, AD-9).

Lecture seule : chaque appel ouvre puis referme sa connexion.
"""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy import Engine, select

from evaldojo.adapters.db import schema
from evaldojo.domain.import_batches import CompleteCommit, latest_complete
from evaldojo.domain.measure import ImportBatch, InstrumentKey, Verdict
from evaldojo.domain.metrics.noise import InstrumentKeyMismatchError, Pass

_BATCH = schema.import_batch
_VERDICT = schema.verdict


def _batch(row: Any) -> ImportBatch:
    values = dict(row._mapping)
    values["reasons"] = tuple(json.loads(values["reasons"]))
    values["warnings"] = tuple(json.loads(values["warnings"]))
    return ImportBatch(**values)


def _verdict(row: Any) -> Verdict:
    values = dict(row._mapping)
    del values["dedup_key"]  # calculé par ``Verdict.dedup_key``
    return Verdict(**values)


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

    def judge_ids(self, campaign_id: str, bench_commit: str | None = None) -> list[str]:
        if bench_commit is None:
            complete = self.latest_complete_commit(campaign_id)
            if complete is None:
                return []
            bench_commit = complete.bench_commit
        query = (
            select(_VERDICT.c.judge_id)
            .where(_VERDICT.c.campaign_id == campaign_id, _VERDICT.c.bench_commit == bench_commit)
            .distinct()
            .order_by(_VERDICT.c.judge_id)
        )
        with self._engine.connect() as connection:
            return [row[0] for row in connection.execute(query)]

    def original_instrument_key(
        self, campaign_id: str, bench_commit: str, judge_id: str
    ) -> InstrumentKey | None:
        query = (
            select(
                _VERDICT.c.model_id, _VERDICT.c.instrument_prompt_hash, _VERDICT.c.rubric_version
            )
            .where(
                _VERDICT.c.campaign_id == campaign_id,
                _VERDICT.c.bench_commit == bench_commit,
                _VERDICT.c.judge_id == judge_id,
                _VERDICT.c.replay_index == 0,
            )
            .distinct()
        )
        with self._engine.connect() as connection:
            keys = [InstrumentKey(*row) for row in connection.execute(query)]
        return keys[0] if len(keys) == 1 else None

    def _judge_verdicts(
        self, campaign_id: str, bench_commit: str | None, judge_id: str, *conditions: Any
    ) -> list[Verdict]:
        if bench_commit is None:
            complete = self.latest_complete_commit(campaign_id)
            if complete is None:
                return []
            bench_commit = complete.bench_commit
        query = (
            select(_VERDICT)
            .where(
                _VERDICT.c.campaign_id == campaign_id,
                _VERDICT.c.bench_commit == bench_commit,
                _VERDICT.c.judge_id == judge_id,
                *conditions,
            )
            .order_by(_VERDICT.c.replay_index, _VERDICT.c.item_key, _VERDICT.c.id)
        )
        with self._engine.connect() as connection:
            return [_verdict(row) for row in connection.execute(query)]

    def verdicts_for_metrics(
        self, campaign_id: str, bench_commit: str | None = None, *, judge_id: str
    ) -> list[Verdict]:
        """Verdicts d'un juge pour les calculs : ``replay_index = 0`` seulement (AD-7).

        Tout calcul ponctuel, toute série et toute comparaison lisent les verdicts par cette
        fonction (point de revue) : les rejeux n'y entrent pas. ``bench_commit`` vaut par
        défaut le dernier commit complet de la campagne (liste vide s'il n'y en a aucun).
        """
        return self._judge_verdicts(
            campaign_id, bench_commit, judge_id, _VERDICT.c.replay_index == 0
        )

    def replay_passes(
        self, campaign_id: str, bench_commit: str | None = None, *, judge_id: str
    ) -> dict[int, Pass]:
        """Passages d'un juge par ``replay_index`` (0 compris), pour ``test_retest_noise``
        seul (AD-15) : ``Pass(clé d'instrument, {item_key: value})``. Lève
        ``InstrumentKeyMismatchError`` si un même rang porte plusieurs clés."""
        by_index: dict[int, list[Verdict]] = {}
        for verdict in self._judge_verdicts(campaign_id, bench_commit, judge_id):
            by_index.setdefault(verdict.replay_index, []).append(verdict)
        passes = {}
        for index, verdicts in sorted(by_index.items()):
            keys = {verdict.instrument_key for verdict in verdicts}
            if len(keys) > 1:
                raise InstrumentKeyMismatchError(
                    f"{judge_id}, rang {index} : plusieurs clés d'instrument "
                    f"{sorted(map(repr, keys))}"
                )
            passes[index] = Pass(keys.pop(), {v.item_key: v.value for v in verdicts})
        return passes

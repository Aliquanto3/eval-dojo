"""Schéma des données de mesure, inspecté sur une base montée par la migration (story 8.2)."""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Callable, Iterator
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

import pytest
from alembic.autogenerate import compare_metadata
from alembic.runtime.migration import MigrationContext
from sqlalchemy import CheckConstraint, Engine, inspect, select
from sqlalchemy.exc import IntegrityError

from evaldojo.adapters.db import schema
from evaldojo.adapters.db.engine import create_db_engine
from evaldojo.adapters.db.measure_store import SqlMeasureWriter
from evaldojo.adapters.db.migrations import upgrade_to_head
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

MEASURE_TABLES = {
    "dataset",
    "item",
    "verdict",
    "judgment_manifest",
    "label",
    "annotation",
    "annotator",
    "calibration_report",
    "import_batch",
}
AD21_VERDICT_COLUMNS = [
    "id",
    "dataset_id",
    "item_key",
    "origin",
    "role",
    "judge_id",
    "model_id",
    "model_version",
    "provider",
    "judged_at",
    "instrument_prompt_hash",
    "rubric_version",
    "prompt_text",
    "output_text",
    "rationale",
    "judgment_type",
    "value",
    "raw_value",
    "error",
    "generator_family",
    "campaign_id",
    "bench_commit",
    "pack_id",
    "judgment_manifest_id",
    "replay_group",
    "replay_index",
    "run_id",
    "llm_call_id",
    "import_batch_id",
    "dedup_key",
]
NOW = datetime(2026, 12, 21, 8, 0, tzinfo=UTC)


@pytest.fixture(scope="module")
def migrated(tmp_path_factory: pytest.TempPathFactory) -> Path:
    database = tmp_path_factory.mktemp("schema") / "evaldojo.sqlite3"
    upgrade_to_head(database)
    return database


@pytest.fixture
def engine(tmp_path: Path) -> Iterator[Engine]:
    database = tmp_path / "evaldojo.sqlite3"
    upgrade_to_head(database)
    engine = create_db_engine(database)
    yield engine
    engine.dispose()


def _columns(database: Path, table: str) -> list[tuple[str, bool, str | None, int]]:
    """``(nom, NOT NULL, défaut, rang dans la clé primaire)`` de chaque colonne."""
    with closing(sqlite3.connect(database)) as connection:
        rows = connection.execute(f"PRAGMA table_info({table})").fetchall()
    return [(name, bool(notnull), default, pk) for _cid, name, _type, notnull, default, pk in rows]


def test_migration_creates_the_nine_measure_tables(migrated: Path) -> None:
    with closing(sqlite3.connect(migrated)) as connection:
        tables = {
            row[0]
            for row in connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        }
    assert tables == MEASURE_TABLES | {"alembic_version"}
    assert set(schema.MEASURE_TABLES) == MEASURE_TABLES


def test_verdict_has_exactly_the_ad21_columns(migrated: Path) -> None:
    columns = {
        name: (notnull, default) for name, notnull, default, _pk in _columns(migrated, "verdict")
    }
    assert list(columns) == AD21_VERDICT_COLUMNS
    assert columns["replay_group"] == (False, None)
    assert columns["replay_index"] == (True, "0")
    assert columns["dedup_key"][0] is True


def test_item_is_identified_by_dataset_and_key(migrated: Path) -> None:
    keys = sorted((pk, name) for name, _nn, _d, pk in _columns(migrated, "item") if pk)
    assert keys == [(1, "dataset_id"), (2, "item_key")]


def test_import_batch_columns(migrated: Path) -> None:
    columns = {name: notnull for name, notnull, _d, _pk in _columns(migrated, "import_batch")}
    assert columns == {
        "id": True,
        "kind": True,
        "relative_path": True,
        "file_sha256": True,
        "campaign_id": False,
        "bench_commit": False,
        "dataset_id": False,
        "accepted": True,
        "refused": True,
        "reasons": True,
        "warnings": True,
        "status": True,
        "created_at": True,
    }


def _unique_indexes(database: Path) -> dict[tuple[str, str], list[str]]:
    found = {}
    with closing(sqlite3.connect(database)) as connection:
        for table in MEASURE_TABLES:
            for _seq, name, unique, _origin, _partial in connection.execute(
                f"PRAGMA index_list({table})"
            ):
                if unique:
                    info = connection.execute(f"PRAGMA index_info('{name}')").fetchall()
                    found[(table, name)] = [row[2] for row in info]
    return found


def test_dedup_key_is_unique_and_no_unique_constraint_is_nullable(migrated: Path) -> None:
    unique = _unique_indexes(migrated)
    unique_columns = {(table, tuple(columns)) for (table, _name), columns in unique.items()}
    for table in ("verdict", "label", "annotation"):
        assert (table, ("dedup_key",)) in unique_columns
    # Les clés primaires (une seule par table, hors ``item``) comptent aussi comme unicités.
    assert ("item", ("dataset_id", "item_key")) in unique_columns

    nullable = {
        table: {name for name, notnull, _d, _pk in _columns(migrated, table) if not notnull}
        for table in MEASURE_TABLES
    }
    offenders = [
        (table, columns)
        for (table, _name), columns in unique.items()
        if set(columns) & nullable[table]
    ]
    assert offenders == []
    # Les clés primaires texte de SQLite admettent NULL sans NOT NULL explicite.
    for table in MEASURE_TABLES:
        for name, notnull, _d, pk in _columns(migrated, table):
            if pk:
                assert notnull, f"{table}.{name}"


def test_migration_matches_the_repository_metadata(migrated: Path) -> None:
    engine = create_db_engine(migrated)
    try:
        with engine.connect() as connection:
            diff = compare_metadata(MigrationContext.configure(connection), schema.metadata)
    finally:
        engine.dispose()
    assert diff == []


def test_migration_checks_and_defaults_match_the_repository_metadata(migrated: Path) -> None:
    """``compare_metadata`` ne compare ni les CHECK ni les défauts : on les compare ici."""

    def normalized(sql: object) -> str:
        return " ".join(str(sql).split())

    engine = create_db_engine(migrated)
    try:
        inspector = inspect(engine)
        for table in schema.metadata.sorted_tables:
            expected_checks = {
                (constraint.name, normalized(constraint.sqltext))
                for constraint in table.constraints
                if isinstance(constraint, CheckConstraint)
            }
            actual_checks = {
                (check["name"], normalized(check["sqltext"]))
                for check in inspector.get_check_constraints(table.name)
            }
            assert actual_checks == expected_checks, table.name
            expected_defaults = {
                column.name: normalized(column.server_default.arg.text)  # type: ignore[union-attr]
                for column in table.columns
                if column.server_default is not None
            }
            actual_defaults = {
                column["name"]: normalized(column["default"])
                for column in inspector.get_columns(table.name)
                if column["default"] is not None
            }
            assert actual_defaults == expected_defaults, table.name
    finally:
        engine.dispose()


def _batch(**overrides: object) -> ImportBatch:
    values: dict[str, object] = {
        "kind": "bench",
        "relative_path": "judgment-opus",
        "file_sha256": "f" * 64,
        "status": "committed",
        "campaign_id": "pilot-20261017",
        "bench_commit": "213ff2b",
        "accepted": 2,
        "refused": 1,
        "reasons": ("ligne 3 : verdict « peut-être » hors table",),
        "warnings": ("moins de 3 rejeux",),
        "created_at": NOW,
    }
    values.update(overrides)
    return ImportBatch(**values)


def _verdict(batch: ImportBatch, manifest: JudgmentManifest, **overrides: object) -> Verdict:
    values: dict[str, object] = {
        "dataset_id": "pilot-20261017",
        "item_key": "pilot-20261017|q1",
        "origin": "bench_import",
        "role": "A",
        "judge_id": "opus",
        "judgment_type": "binary",
        "value": "true",
        "rubric_version": "set-a@abc",
        "campaign_id": "pilot-20261017",
        "bench_commit": "213ff2b",
        "judgment_manifest_id": manifest.id,
        "replay_group": "opus",
        "import_batch_id": batch.id,
        "judged_at": NOW,
    }
    values.update(overrides)
    return Verdict(**values)


def _seed(writer: SqlMeasureWriter) -> tuple[ImportBatch, JudgmentManifest]:
    batch = _batch()
    manifest = JudgmentManifest(
        campaign_id="pilot-20261017",
        bench_commit="213ff2b",
        judge_id="opus",
        manifest_hash="sha256:abc",
        import_batch_id=batch.id,
    )
    writer.add_import_batch(batch)
    writer.add_datasets([Dataset(id="pilot-20261017", kind="bench", created_at=NOW)])
    writer.add_items(
        [
            Item(dataset_id="pilot-20261017", item_key=key, import_batch_id=batch.id)
            for key in ("pilot-20261017|q1", "pilot-20261017|q2")
        ]
    )
    writer.add_judgment_manifest(manifest)
    return batch, manifest


def test_writer_round_trip(engine: Engine) -> None:
    with engine.begin() as connection:
        writer = SqlMeasureWriter(connection)
        batch, manifest = _seed(writer)
        verdict = _verdict(batch, manifest)
        writer.add_verdicts([verdict])
        writer.add_annotators([Annotator(id="anael")])
        writer.add_labels(
            [
                Label(
                    dataset_id="pilot-20261017",
                    item_key="pilot-20261017|q1",
                    author="anael",
                    value="undecidable",
                    bench_commit="213ff2b",
                    import_batch_id=batch.id,
                )
            ]
        )
        writer.add_annotations(
            [
                Annotation(
                    dataset_id="pilot-20261017",
                    item_key="pilot-20261017|q2",
                    annotator_id="anael",
                    value="false",
                    blind=True,
                )
            ]
        )
        writer.add_calibration_report(
            CalibrationReport(
                campaign_id="pilot-20261017",
                bench_commit="213ff2b",
                import_batch_id=batch.id,
                report='{"tpr": 1.0}',
            )
        )

    with engine.connect() as connection:
        row = connection.execute(select(schema.verdict)).one()._mapping
        stored_batch = connection.execute(select(schema.import_batch)).one()._mapping
        raw_dates = connection.exec_driver_sql(
            "SELECT judged_at, (SELECT created_at FROM import_batch) FROM verdict"
        ).one()
        label_row = connection.execute(select(schema.label)).one()._mapping

    assert row["dedup_key"] == verdict.dedup_key
    assert row["replay_index"] == 0
    assert row["model_id"] is None and row["output_text"] is None
    assert row["judged_at"] == NOW
    assert tuple(raw_dates) == ("2026-12-21T08:00:00.000000Z", "2026-12-21T08:00:00.000000Z")
    assert json.loads(stored_batch["reasons"]) == ["ligne 3 : verdict « peut-être » hors table"]
    assert json.loads(stored_batch["warnings"]) == ["moins de 3 rejeux"]
    assert (stored_batch["accepted"], stored_batch["refused"]) == (2, 1)
    assert label_row["value"] == "undecidable"
    assert (
        label_row["dedup_key"]
        == Label(
            dataset_id="pilot-20261017",
            item_key="pilot-20261017|q1",
            author="anael",
            value="undecidable",
            bench_commit="213ff2b",
            import_batch_id=batch.id,
        ).dedup_key
    )


def _refused(engine: Engine, build: Callable[..., None]) -> None:
    with pytest.raises(IntegrityError), engine.begin() as connection:
        writer = SqlMeasureWriter(connection)
        batch, manifest = _seed(writer)
        build(writer, batch, manifest)


def test_duplicate_dedup_key_is_refused_but_a_replay_is_not(engine: Engine) -> None:
    with engine.begin() as connection:
        writer = SqlMeasureWriter(connection)
        batch, manifest = _seed(writer)
        writer.add_verdicts([_verdict(batch, manifest), _verdict(batch, manifest, replay_index=1)])
    with pytest.raises(IntegrityError), engine.begin() as connection:
        SqlMeasureWriter(connection).add_verdicts([_verdict(batch, manifest)])


@pytest.mark.parametrize(
    "overrides",
    [
        {"value": "peut-être"},
        {"judgment_type": "pairwise", "value": "true"},
        {"judgment_type": "ordinal", "value": "1.5"},
        {"judgment_type": "ordinal", "value": "03"},
        {"origin": "learner"},
        {"role": "D"},
        {"item_key": "pilot-20261017|absent"},
    ],
)
def test_invalid_verdicts_are_refused(engine: Engine, overrides: dict[str, object]) -> None:
    _refused(engine, lambda w, b, m: w.add_verdicts([_verdict(b, m, **overrides)]))


@pytest.mark.parametrize("value", ["-3", "0", "3", "invalid"])
def test_ordinal_values_are_signed_integers_or_invalid(engine: Engine, value: str) -> None:
    with engine.begin() as connection:
        writer = SqlMeasureWriter(connection)
        batch, manifest = _seed(writer)
        writer.add_verdicts([_verdict(batch, manifest, judgment_type="ordinal", value=value)])


def test_label_needs_a_known_annotator(engine: Engine) -> None:
    _refused(
        engine,
        lambda w, b, m: w.add_labels(
            [
                Label(
                    dataset_id="pilot-20261017",
                    item_key="pilot-20261017|q1",
                    author="inconnu",
                    value="true",
                    bench_commit="213ff2b",
                    import_batch_id=b.id,
                )
            ]
        ),
    )


def test_batch_status_is_committed_or_failed(engine: Engine) -> None:
    with pytest.raises(IntegrityError), engine.begin() as connection:
        SqlMeasureWriter(connection).add_import_batch(_batch(status="pending"))


def test_negative_replay_index_is_refused_by_the_domain_and_the_database(engine: Engine) -> None:
    with engine.begin() as connection:
        writer = SqlMeasureWriter(connection)
        batch, manifest = _seed(writer)
        writer.add_verdicts([_verdict(batch, manifest)])
    with pytest.raises(ValueError, match="replay_index"):
        _ = _verdict(batch, manifest, replay_index=-1).dedup_key
    with pytest.raises(IntegrityError), engine.begin() as connection:
        connection.exec_driver_sql("UPDATE verdict SET replay_index = -1")

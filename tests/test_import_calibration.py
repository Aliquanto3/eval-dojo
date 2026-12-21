"""Import de ``calibration-report.json`` (story 8.4, AD-9, AD-20)."""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
from typing import Any

import pytest

import evaldojo.cli as cli
from evaldojo.domain.hashing import canonical_json
from tests.bench_fixture import BENCH_COMMIT, CAMPAIGN, KEYS, write_judge
from tests.calibration_fixture import (
    confusion,
    label_line,
    report,
    rows,
    run_import,
    without,
    write_labels,
    write_report,
)

REPORT_PATH = f"campaigns/{CAMPAIGN}/calibration-report.json"
BATCH_SQL = (
    "SELECT status, accepted, refused, reasons FROM import_batch "
    f"WHERE relative_path = '{REPORT_PATH}'"
)


@pytest.fixture
def migrated(data_dir: Path, capsys: pytest.CaptureFixture[str]) -> Path:
    assert cli.main(["migrate"]) == 0
    capsys.readouterr()
    return data_dir / "evaldojo.sqlite3"


@pytest.fixture
def bench(tmp_path: Path) -> Path:
    root = tmp_path / "bench"
    write_judge(root, "opus")
    return root


def test_report_is_read_by_name_and_keeps_only_the_useful_fields(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_report(bench, report())
    write_labels(bench, [label_line(KEYS[0], True, "anael")])

    assert run_import(bench) == 0

    ((campaign, commit, batch_id, text),) = rows(
        migrated,
        "SELECT campaign_id, bench_commit, import_batch_id, report FROM calibration_report",
    )
    assert (campaign, commit) == (CAMPAIGN, BENCH_COMMIT)
    stored = json.loads(text)
    # Seuls les champs lus : ni ``cost``, ni ``stratified``, ni ``accuracy``, ni ``qwen``.
    assert set(stored) == {"campaign", "labels", "configurations"}
    opus = stored["configurations"][2]
    assert set(opus) == {"id", "kind", "status", "classes", "qwen_bias"}
    assert opus["classes"]["tpr"] == pytest.approx(1.0)
    assert opus["classes"]["tnr"] == pytest.approx(0.75)
    assert opus["classes"]["scott_pi"] == pytest.approx(0.84)
    assert opus["qwen_bias"]["bias"] == pytest.approx(0.02)
    assert opus["qwen_bias"]["diff_ci"] == {
        "low": pytest.approx(-0.0698),
        "high": pytest.approx(0.116),
    }
    assert "accuracy" not in opus["classes"]
    assert stored["configurations"][0] == {
        "id": "winnow",
        "kind": "judge",
        "status": "absent",
        "classes": None,
        "qwen_bias": None,
    }
    assert text == canonical_json(stored)

    ((status, accepted, refused, reasons, relative, sha, kind, b_campaign, b_commit, bid),) = rows(
        migrated,
        "SELECT status, accepted, refused, reasons, relative_path, file_sha256, kind, "
        f"campaign_id, bench_commit, id FROM import_batch WHERE relative_path = '{REPORT_PATH}'",
    )
    assert (status, accepted, refused, reasons) == ("committed", 1, 0, "[]")
    assert (relative, kind, b_campaign, b_commit) == (REPORT_PATH, "bench", CAMPAIGN, BENCH_COMMIT)
    assert sha == hashlib.sha256(path.read_bytes()).hexdigest()
    assert bid == batch_id
    # Ordre AD-9 : jugements, puis étiquettes, puis rapport.
    order = rows(migrated, "SELECT relative_path FROM import_batch ORDER BY created_at, rowid")
    assert [row[0] for row in order] == [
        f"campaigns/{CAMPAIGN}/judgment-opus",
        "calibration/labels.jsonl",
        REPORT_PATH,
    ]
    assert f"{REPORT_PATH} : importé, 1 acceptée(s), 0 refusée(s)" in capsys.readouterr().out


def test_null_measures_are_accepted(migrated: Path, bench: Path) -> None:
    document = report()
    document["configurations"][2]["classes"].update(tpr=None, tpr_ci_low=None, scott_pi=None)
    write_report(bench, document)
    assert run_import(bench) == 0
    ((text,),) = rows(migrated, "SELECT report FROM calibration_report")
    assert json.loads(text)["configurations"][2]["classes"]["scott_pi"] is None


def _mutated(*path: str | int, value: Any) -> dict[str, Any]:
    document = report()
    node: Any = document
    for step in path[:-1]:
        node = node[step]
    node[path[-1]] = value
    return document


BAD_REPORTS = {
    "tpr absent": without(report(), "configurations", 2, "classes", "tpr"),
    "classes absent": without(report(), "configurations", 2, "classes"),
    "diff_ci absent": without(report(), "configurations", 2, "qwen_bias", "diff_ci"),
    "bias absent": without(report(), "configurations", 2, "qwen_bias", "bias"),
    "labels absent": without(report(), "labels"),
    "configurations absent": without(report(), "configurations"),
    "scott_pi texte": _mutated("configurations", 2, "classes", "scott_pi", value="0.84"),
    "tpr booléen": _mutated("configurations", 2, "classes", "tpr", value=True),
    "tp flottant": _mutated("configurations", 2, "classes", "tp", value=88.0),
    "tp négatif": _mutated("configurations", 2, "classes", "tp", value=-1),
    "low texte": _mutated("configurations", 2, "qwen_bias", "diff_ci", "low", value="x"),
    "id vide": _mutated("configurations", 2, "id", value=""),
}


@pytest.mark.parametrize("name", sorted(BAD_REPORTS))
def test_missing_or_mistyped_read_field_refuses_the_file(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str], name: str
) -> None:
    write_report(bench, BAD_REPORTS[name])
    assert run_import(bench) == 1
    ((status, accepted, refused, reasons),) = rows(migrated, BATCH_SQL)
    assert (status, accepted, refused) == ("failed", 0, 1)
    assert reasons.startswith('["rapport invalide : ')
    assert rows(migrated, "SELECT count(*) FROM calibration_report") == [(0,)]
    assert f"{REPORT_PATH} : refusé" in capsys.readouterr().out


def test_judge_measured_without_qwen_bias_is_refused(migrated: Path, bench: Path) -> None:
    write_report(bench, without(report(), "configurations", 2, "qwen_bias"))
    assert run_import(bench) == 1
    assert "qwen_bias : absent pour un juge mesuré" in rows(migrated, BATCH_SQL)[0][3]


def test_nan_is_refused(migrated: Path, bench: Path) -> None:
    text = json.dumps(report()).replace('"scott_pi": 0.84', '"scott_pi": NaN')
    assert "NaN" in text
    write_report(bench, text)
    assert run_import(bench) == 1
    assert rows(migrated, "SELECT count(*) FROM calibration_report") == [(0,)]


@pytest.mark.parametrize(
    ("content", "reason"),
    [
        ("{pas du json", "calibration-report.json illisible : "),
        ("[]", "calibration-report.json n'est pas un objet JSON"),
    ],
)
def test_unreadable_report_is_refused(
    migrated: Path, bench: Path, content: str, reason: str
) -> None:
    write_report(bench, content)
    assert run_import(bench) == 1
    assert rows(migrated, BATCH_SQL)[0][3].startswith(f'["{reason}')


def test_report_of_another_campaign_is_refused(migrated: Path, bench: Path) -> None:
    write_report(bench, report("autre"))
    assert run_import(bench) == 1
    assert rows(migrated, BATCH_SQL) == [
        (
            "failed",
            0,
            1,
            f'["campagne du rapport « autre » différente de la campagne demandée « {CAMPAIGN} »"]',
        )
    ]


def test_failed_report_does_not_undo_the_labels(migrated: Path, bench: Path) -> None:
    write_labels(bench, [label_line(KEYS[0], True, "anael")])
    write_report(bench, "{")
    assert run_import(bench) == 1
    assert rows(migrated, "SELECT count(*) FROM label") == [(1,)]


def test_missing_report_is_skipped_without_batch(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run_import(bench) == 0
    assert rows(migrated, BATCH_SQL) == []
    assert f"{REPORT_PATH} : sauté" in capsys.readouterr().out


def test_report_confusion_helper_is_the_bench_shape() -> None:
    assert confusion()["tp"] + confusion()["fp"] + confusion()["fn"] + confusion()["tn"] == 100


# --- AD-20 : aucun calcul de domain.metrics ne lit le rapport -------------------------------

METRICS = Path(__file__).resolve().parents[1] / "src" / "evaldojo" / "domain" / "metrics"


def test_no_metric_reads_the_calibration_report() -> None:
    sources = sorted(METRICS.glob("*.py"))
    assert sources, "domain/metrics introuvable"
    for path in sources:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
        names |= {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
        imported = {
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, ast.Import | ast.ImportFrom)
            for alias in node.names
        }
        modules = {node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
        assert not any("calibration" in name.lower() for name in names | imported | modules), (
            path.name
        )
        assert not any(
            module.startswith(("evaldojo.adapters", "evaldojo.ports")) for module in modules
        )


# --- Réimport (8.5) et complétude ------------------------------------------------------------


def test_unchanged_report_is_ignored_modified_one_refused_then_replaced(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_report(bench, report())
    assert run_import(bench) == 0
    ((old_id,),) = rows(
        migrated,
        "SELECT id FROM import_batch WHERE relative_path = ?".replace("?", repr(REPORT_PATH)),
    )
    capsys.readouterr()

    assert run_import(bench) == 0
    assert (
        f"{REPORT_PATH} : ignoré (déjà importé sous ce bench_commit, même sha256)"
        in capsys.readouterr().out
    )
    assert rows(migrated, "SELECT count(*) FROM calibration_report") == [(1,)]

    changed = report()
    changed["configurations"][2]["classes"]["tpr"] = 0.5
    write_report(bench, changed)
    assert run_import(bench) == 1
    assert f"{REPORT_PATH} : refusé (données modifiées" in capsys.readouterr().out
    assert rows(migrated, "SELECT count(*) FROM calibration_report") == [(1,)]

    assert run_import(bench, "--replace") == 0
    ((text, batch_id),) = rows(migrated, "SELECT report, import_batch_id FROM calibration_report")
    assert json.loads(text)["configurations"][2]["classes"]["tpr"] == pytest.approx(0.5)
    assert batch_id != old_id
    assert rows(migrated, f"SELECT count(*) FROM import_batch WHERE id = '{old_id}'") == [(0,)]


def test_failed_report_batch_is_retried(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_report(bench, "{")
    assert run_import(bench) == 1
    ((failed_id,),) = rows(migrated, "SELECT id FROM import_batch WHERE status = 'failed'")
    write_report(bench, report())
    capsys.readouterr()
    assert cli.main(["import", "--retry", failed_id, "--data", str(bench)]) == 0
    assert f"Reprise du lot {failed_id} ({REPORT_PATH})" in capsys.readouterr().out
    assert rows(migrated, "SELECT count(*) FROM calibration_report") == [(1,)]
    assert rows(
        migrated,
        "SELECT status FROM import_batch WHERE relative_path = ? ORDER BY created_at".replace(
            "?", repr(REPORT_PATH)
        ),
    ) == [
        ("failed",),
        ("committed",),
    ]


def test_latest_complete_commit_sees_the_campaign_after_a_real_import(
    migrated: Path, bench: Path
) -> None:
    from evaldojo.adapters.db.engine import create_db_engine
    from evaldojo.adapters.db.measure_reader import SqlMeasureReader

    engine = create_db_engine(migrated)
    try:
        reader = SqlMeasureReader(engine)
        write_labels(bench, [label_line(KEYS[0], True, "anael")])
        assert run_import(bench) == 0
        assert reader.latest_complete_commit(CAMPAIGN) is None  # pas encore de rapport

        write_report(bench, report())
        assert run_import(bench) == 0
        complete = reader.latest_complete_commit(CAMPAIGN)
        assert complete is not None and complete.bench_commit == BENCH_COMMIT

        # Relire les étiquettes (ignorées) ou le rapport ne casse pas la complétude.
        assert run_import(bench) == 0
        assert reader.latest_complete_commit(CAMPAIGN) == complete
        # Une campagne sans étiquettes (lot absent) n'est pas complète.
        assert reader.latest_complete_commit("autre") is None
    finally:
        engine.dispose()

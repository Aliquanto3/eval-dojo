"""Réimport sans doublon, ``--replace``, ``import --retry`` et ``latest_complete_commit``
(story 8.5, AD-7, AD-9)."""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import closing
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest

import evaldojo.cli as cli
from evaldojo.adapters.db.engine import create_db_engine
from evaldojo.adapters.db.measure_reader import SqlMeasureReader
from evaldojo.adapters.db.measure_store import SqlMeasureSession
from evaldojo.app.ingest.reimport import (
    ALREADY_IMPORTED,
    MODIFIED_DATA,
    Decision,
    batch_transaction,
    decide,
)
from evaldojo.domain.import_batches import (
    CompleteCommit,
    complete_commits,
    is_calibration_report_path,
    is_labels_path,
    latest_complete,
)
from evaldojo.domain.measure import ImportBatch
from tests.bench_fixture import (
    BENCH_COMMIT,
    CAMPAIGN,
    KEYS,
    line_v1,
    manifest,
    write_folder,
    write_judge,
)

OTHER_COMMIT = "9f8e7d6"
OPUS_PATH = f"campaigns/{CAMPAIGN}/judgment-opus"
# Chemins confirmés par 8.4 sur le banc réel : étiquettes communes à la racine de --data.
LABELS = "calibration/labels.jsonl"
REPORT = f"campaigns/{CAMPAIGN}/calibration-report.json"


def _rows(database: Path, sql: str) -> list[tuple]:
    with closing(sqlite3.connect(database)) as connection:
        return connection.execute(sql).fetchall()


def _import(bench: Path, *extra: str, commit: str = BENCH_COMMIT) -> int:
    return cli.main(
        ["import", "bench", "--campaign", CAMPAIGN, "--bench-commit", commit]
        + ["--data", str(bench), *extra]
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
    write_judge(root, "gemini")
    return root


def _rewrite_opus(bench: Path, keys: tuple[str, ...]) -> None:
    lines = "".join(json.dumps(line_v1(key)) + "\n" for key in keys)
    (bench / "campaigns" / CAMPAIGN / "judgment-opus" / "judgment.jsonl").write_text(
        lines, encoding="utf-8"
    )


def _counts(database: Path) -> dict[str, int]:
    tables = ("import_batch", "verdict", "judgment_manifest", "item", "dataset")
    return {table: _rows(database, f"SELECT count(*) FROM {table}")[0][0] for table in tables}


# --- Même commande relancée ----------------------------------------------------------------


def test_same_import_again_ignores_every_folder_and_adds_nothing(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _import(bench) == 0
    before = _counts(migrated)
    batches = _rows(migrated, "SELECT id, status, created_at FROM import_batch ORDER BY id")
    capsys.readouterr()

    assert _import(bench) == 0
    out = capsys.readouterr().out
    assert (
        _counts(migrated)
        == before
        == {
            "import_batch": 2,
            "verdict": 6,
            "judgment_manifest": 2,
            "item": 3,
            "dataset": 1,
        }
    )
    assert _rows(migrated, "SELECT id, status, created_at FROM import_batch ORDER BY id") == batches
    assert f"judgment-opus : ignoré ({ALREADY_IMPORTED})" in out
    assert f"judgment-gemini : ignoré ({ALREADY_IMPORTED})" in out


# --- sha256 changé sous le même commit -----------------------------------------------------


def test_modified_folder_is_refused_without_writing(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _import(bench) == 0
    before = _counts(migrated)
    old_id = _rows(migrated, f"SELECT id FROM import_batch WHERE relative_path = '{OPUS_PATH}'")
    capsys.readouterr()
    _rewrite_opus(bench, KEYS[:2])

    assert _import(bench) == 1
    out = capsys.readouterr().out
    assert _counts(migrated) == before
    assert (
        f"judgment-opus : refusé ({MODIFIED_DATA} (lot {old_id[0][0]}) : "
        "relancez avec --replace pour le remplacer)"
    ) in out
    assert f"judgment-gemini : ignoré ({ALREADY_IMPORTED})" in out


def test_replace_deletes_the_old_batch_and_imports_the_new_one(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _import(bench) == 0
    ((old_id, old_sha),) = _rows(
        migrated,
        f"SELECT id, file_sha256 FROM import_batch WHERE relative_path = '{OPUS_PATH}'",
    )
    _rewrite_opus(bench, KEYS[:2])
    capsys.readouterr()

    assert _import(bench, "--replace") == 0
    out = capsys.readouterr().out
    rows = _rows(
        migrated,
        "SELECT id, status, accepted, file_sha256, warnings FROM import_batch "
        f"WHERE relative_path = '{OPUS_PATH}'",
    )
    assert len(rows) == 1
    new_id, status, accepted, new_sha, warnings = rows[0]
    assert (status, accepted) == ("committed", 2)
    assert new_id != old_id and new_sha != old_sha
    assert json.loads(warnings) == [
        f"remplace le lot {old_id} (sha256 {old_sha}, 3 ligne(s) acceptée(s) supprimée(s))"
    ]
    assert _rows(migrated, f"SELECT count(*) FROM verdict WHERE import_batch_id = '{old_id}'") == [
        (0,)
    ]
    assert _rows(
        migrated, "SELECT judge_id, count(*) FROM verdict GROUP BY judge_id ORDER BY judge_id"
    ) == [("gemini", 3), ("opus", 2)]
    assert _rows(migrated, "SELECT judge_id FROM judgment_manifest ORDER BY judge_id") == [
        ("gemini",),
        ("opus",),
    ]
    # Aucun item ne disparaît (nés du lot de gemini, importé avant opus).
    gemini = _rows(migrated, "SELECT id FROM import_batch WHERE relative_path LIKE '%gemini'")
    assert _rows(migrated, "SELECT DISTINCT import_batch_id FROM item") == gemini
    assert _rows(migrated, "SELECT count(*) FROM item") == [(3,)]
    assert "judgment-opus : importé, 2 acceptée(s)" in out
    assert f"avertissement : remplace le lot {old_id}" in out
    assert f"judgment-gemini : ignoré ({ALREADY_IMPORTED})" in out


def test_replace_with_a_broken_folder_keeps_the_old_batch(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _import(bench) == 0
    before = _rows(migrated, "SELECT id, status FROM import_batch ORDER BY id")
    (bench / "campaigns" / CAMPAIGN / "judgment-opus" / "manifest.json").unlink()

    assert _import(bench, "--replace") == 1
    batches = _rows(
        migrated, f"SELECT status FROM import_batch WHERE relative_path = '{OPUS_PATH}'"
    )
    assert sorted(batches) == [("committed",), ("failed",)]
    assert set(before) <= set(_rows(migrated, "SELECT id, status FROM import_batch"))
    assert _rows(migrated, "SELECT count(*) FROM verdict") == [(6,)]


@pytest.fixture
def stores(migrated: Path) -> Iterator[tuple[SqlMeasureSession, SqlMeasureReader]]:
    engine = create_db_engine(migrated)
    yield SqlMeasureSession(engine), SqlMeasureReader(engine)
    engine.dispose()


def test_replace_is_one_transaction_rolled_back_on_error(
    migrated: Path, bench: Path, stores: tuple[SqlMeasureSession, SqlMeasureReader]
) -> None:
    assert _import(bench) == 0
    session, reader = stores
    old = reader.committed_batch(CAMPAIGN, BENCH_COMMIT, OPUS_PATH)
    assert old is not None
    decision = decide(
        reader,
        campaign_id=CAMPAIGN,
        bench_commit=BENCH_COMMIT,
        relative_path=OPUS_PATH,
        file_sha256="0" * 64,
        replace=True,
    )
    assert decision == Decision(action="import", replaces=old)
    new = replace(old, id="nouveau-lot", file_sha256="0" * 64)

    with pytest.raises(RuntimeError, match="panne"):
        with batch_transaction(session, new, decision):
            raise RuntimeError("panne au milieu du lot")

    assert reader.committed_batch(CAMPAIGN, BENCH_COMMIT, OPUS_PATH) == old
    assert reader.import_batch("nouveau-lot") is None
    assert _rows(migrated, f"SELECT count(*) FROM verdict WHERE import_batch_id = '{old.id}'") == [
        (3,)
    ]


def test_decide_without_previous_batch_imports(
    stores: tuple[SqlMeasureSession, SqlMeasureReader],
) -> None:
    _, reader = stores
    assert decide(
        reader, campaign_id=CAMPAIGN, bench_commit=BENCH_COMMIT, relative_path=OPUS_PATH,
        file_sha256="0" * 64, replace=True,
    ) == Decision(action="import")  # fmt: skip


# --- Nouveau bench_commit ------------------------------------------------------------------


def test_new_bench_commit_creates_new_batches_and_keeps_old_ones(
    migrated: Path, bench: Path
) -> None:
    assert _import(bench) == 0
    old = _rows(migrated, "SELECT * FROM import_batch ORDER BY id")
    _rewrite_opus(bench, KEYS[:2])

    assert _import(bench, commit=OTHER_COMMIT) == 0
    assert set(old) <= set(_rows(migrated, "SELECT * FROM import_batch"))
    assert _rows(
        migrated,
        "SELECT bench_commit, count(*) FROM import_batch WHERE status = 'committed' "
        "GROUP BY bench_commit ORDER BY bench_commit",
    ) == [(BENCH_COMMIT, 2), (OTHER_COMMIT, 2)]
    assert _rows(migrated, "SELECT bench_commit, count(*) FROM verdict GROUP BY 1 ORDER BY 1") == [
        (BENCH_COMMIT, 6),
        (OTHER_COMMIT, 5),
    ]


# --- import --retry ------------------------------------------------------------------------


def _failed_opus(migrated: Path, bench: Path) -> str:
    manifest = bench / "campaigns" / CAMPAIGN / "judgment-opus" / "manifest.json"
    saved = manifest.read_bytes()
    manifest.unlink()
    assert _import(bench) == 1
    manifest.write_bytes(saved)  # correction du fichier
    ((batch_id,),) = _rows(migrated, "SELECT id FROM import_batch WHERE status = 'failed'")
    return batch_id


def _retry(batch_id: str, bench: Path | None, *extra: str) -> int:
    data = [] if bench is None else ["--data", str(bench)]
    return cli.main(["import", "--retry", batch_id, *data, *extra])


def test_retry_replays_a_failed_batch_into_a_new_batch(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    failed_id = _failed_opus(migrated, bench)
    failed_row = _rows(migrated, f"SELECT * FROM import_batch WHERE id = '{failed_id}'")
    capsys.readouterr()

    assert _retry(failed_id, bench) == 0
    out = capsys.readouterr().out
    # Le lot failed reste en historique, inchangé ; le nouveau lot porte la reprise.
    assert _rows(migrated, f"SELECT * FROM import_batch WHERE id = '{failed_id}'") == failed_row
    rows = _rows(
        migrated,
        "SELECT status, accepted, warnings FROM import_batch "
        f"WHERE relative_path = '{OPUS_PATH}' AND id != '{failed_id}'",
    )
    assert rows == [("committed", 3, json.dumps([f"reprise du lot {failed_id}"]))]
    assert _rows(migrated, "SELECT count(*) FROM verdict WHERE judge_id = 'opus'") == [(3,)]
    assert f"Reprise du lot {failed_id} ({OPUS_PATH}) :" in out
    assert "judgment-opus : importé, 3 acceptée(s), 0 refusée(s)" in out

    # Une seconde reprise ne duplique rien : le dossier est déjà importé.
    before = _counts(migrated)
    assert _retry(failed_id, bench) == 0
    assert _counts(migrated) == before
    assert f"judgment-opus : ignoré ({ALREADY_IMPORTED})" in capsys.readouterr().out


def test_retry_refuses_unknown_committed_or_missing_data(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _import(bench) == 0
    ((committed_id,),) = _rows(
        migrated, f"SELECT id FROM import_batch WHERE relative_path = '{OPUS_PATH}'"
    )
    capsys.readouterr()

    assert _retry("inconnu", bench) == 1
    assert "Lot introuvable : inconnu" in capsys.readouterr().err
    assert _retry(committed_id, bench) == 1
    assert f"Le lot {committed_id} est committed : seul un lot failed se reprend." in (
        capsys.readouterr().err
    )
    assert _retry(committed_id, None) == 1
    assert "--retry demande --data" in capsys.readouterr().err
    assert cli.main(["import", "--data", str(bench)]) == 1
    assert "--data et --bench-repo du groupe import ne servent qu'avec --retry." in (
        capsys.readouterr().err
    )
    assert cli.main(["import", "--bench-repo", str(bench)]) == 1
    assert "ne servent qu'avec --retry" in capsys.readouterr().err


def test_retry_with_bench_repo_records_the_ancestry_warning(migrated: Path, tmp_path: Path) -> None:
    root = tmp_path / "bench"
    document = manifest("opus")
    document["informative"]["code_commit"] = None
    write_folder(root, "opus", [line_v1(key) for key in KEYS], document)
    failed_id = _failed_opus(migrated, root)

    assert _retry(failed_id, root, "--bench-repo", str(tmp_path)) == 0
    ((warnings,),) = _rows(migrated, "SELECT warnings FROM import_batch WHERE status = 'committed'")
    assert json.loads(warnings) == [
        "code_commit nul : ascendance non vérifiable",
        f"reprise du lot {failed_id}",
    ]


def test_retry_of_a_folder_that_disappeared(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    failed_id = _failed_opus(migrated, bench)
    folder = bench / "campaigns" / CAMPAIGN / "judgment-opus"
    for path in folder.iterdir():
        path.unlink()
    folder.rmdir()
    capsys.readouterr()

    assert _retry(failed_id, bench) == 1
    assert f"Dossier du lot {failed_id} introuvable : {OPUS_PATH}" in capsys.readouterr().err


def test_duplicate_dedup_key_in_one_file_keeps_the_first_line(
    migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "bench"
    first = line_v1(KEYS[0])
    write_folder(root, "opus", [first, line_v1(KEYS[0], verdict=False), line_v1(KEYS[1])])

    assert _import(root) == 0
    assert _rows(migrated, "SELECT status, accepted, refused, reasons FROM import_batch") == [
        (
            "committed",
            2,
            1,
            json.dumps(["ligne 2 : doublon de dedup_key (gardée : ligne 1)"], ensure_ascii=False),
        )
    ]
    assert _rows(migrated, f"SELECT value FROM verdict WHERE item_key = '{KEYS[0]}'") == [("true",)]


# --- latest_complete_commit ----------------------------------------------------------------


def _add_batch(session: SqlMeasureSession, path: str, commit: str, status: str) -> ImportBatch:
    batch = ImportBatch(
        kind="bench",
        relative_path=path,
        file_sha256="f" * 64,
        status=status,  # type: ignore[arg-type]
        campaign_id=CAMPAIGN,
        bench_commit=commit,
    )
    with session.transaction() as writer:
        writer.add_import_batch(batch)
    return batch


def test_latest_complete_commit_returns_the_last_complete_one(
    migrated: Path, bench: Path, stores: tuple[SqlMeasureSession, SqlMeasureReader]
) -> None:
    session, reader = stores
    assert _import(bench) == 0
    assert _import(bench, commit=OTHER_COMMIT) == 0
    assert reader.latest_complete_commit(CAMPAIGN) is None

    gemini = f"campaigns/{CAMPAIGN}/judgment-gemini"  # premier dossier importé
    first = reader.committed_batch(CAMPAIGN, BENCH_COMMIT, gemini)
    second = reader.committed_batch(CAMPAIGN, OTHER_COMMIT, gemini)
    assert first is not None and second is not None

    # Chemins exacts des lots d'étiquettes et de rapport écrits par 8.4.
    _add_batch(session, "calibration/labels.jsonl", BENCH_COMMIT, "committed")
    _add_batch(session, f"campaigns/{CAMPAIGN}/calibration-report.json", BENCH_COMMIT, "committed")
    _add_batch(session, "calibration/labels.jsonl", OTHER_COMMIT, "committed")
    _add_batch(session, f"campaigns/{CAMPAIGN}/calibration-report.json", OTHER_COMMIT, "failed")

    # Date d'import : celle du premier lot committed du commit (son premier import).
    assert reader.latest_complete_commit(CAMPAIGN) == CompleteCommit(
        bench_commit=BENCH_COMMIT, imported_at=first.created_at
    )
    assert reader.latest_complete_commit("autre-campagne") is None

    # Le rapport du second commit, repris et committed : le second commit devient le dernier.
    _add_batch(session, REPORT, OTHER_COMMIT, "committed")
    assert reader.latest_complete_commit(CAMPAIGN) == CompleteCommit(
        bench_commit=OTHER_COMMIT, imported_at=second.created_at
    )


def test_replace_on_an_older_commit_keeps_the_latest_complete_commit(
    migrated: Path, bench: Path, stores: tuple[SqlMeasureSession, SqlMeasureReader]
) -> None:
    """AD-7 : un --replace sur un commit plus ancien n'en fait pas le dernier importé."""
    session, reader = stores
    for commit in (BENCH_COMMIT, OTHER_COMMIT):
        assert _import(bench, commit=commit) == 0
        _add_batch(session, LABELS, commit, "committed")
        _add_batch(session, REPORT, commit, "committed")
    latest = reader.latest_complete_commit(CAMPAIGN)
    assert latest is not None and latest.bench_commit == OTHER_COMMIT

    _rewrite_opus(bench, KEYS[:2])
    assert _import(bench, "--replace", commit=BENCH_COMMIT) == 0
    assert reader.latest_complete_commit(CAMPAIGN) == latest


def _batch(path: str, status: str = "committed", commit: str = "c1", minute: int = 0):
    return ImportBatch(
        kind="bench",
        relative_path=path,
        file_sha256="f" * 64,
        status=status,  # type: ignore[arg-type]
        campaign_id=CAMPAIGN,
        bench_commit=commit,
        created_at=datetime(2026, 12, 21, 10, minute, tzinfo=UTC),
    )


def test_complete_commits_rules() -> None:
    judge = "campaigns/c/judgment-opus"
    whole = [_batch(judge), _batch(LABELS, minute=1), _batch(REPORT, minute=2)]
    expected = CompleteCommit(
        bench_commit="c1", imported_at=datetime(2026, 12, 21, 10, 0, tzinfo=UTC)
    )
    assert latest_complete(whole) == expected
    # Un dossier failed puis repris committed compte ; un dossier resté failed bloque.
    assert latest_complete([_batch(judge, "failed", minute=5), *whole]) == expected
    assert latest_complete([*whole, _batch("campaigns/c/judgment-gemini", "failed")]) is None
    # Sans étiquettes, sans rapport ou sans dossier de jugement : incomplet.
    assert latest_complete(whole[:1] + whole[2:]) is None
    assert latest_complete(whole[:2]) is None
    assert latest_complete(whole[1:]) is None
    # Deux commits complets : le dernier importé, à égalité départagé par le commit.
    later = [_batch(p, commit="c0", minute=9) for p in (judge, LABELS, REPORT)]
    assert [c.bench_commit for c in complete_commits([*whole, *later])] == ["c1", "c0"]
    same = [_batch(p, commit="c2", minute=0) for p in (judge, LABELS, REPORT)]
    assert latest_complete([*same, *whole]) == replace(expected, bench_commit="c2")


@pytest.mark.parametrize(
    ("path", "labels", "report"),
    [
        (LABELS, True, False),
        ("calibration/labels.jsonl", True, False),
        (REPORT, False, True),
        ("calibration-report.json", False, True),
        ("campaigns/c/judgment-calibration", False, False),
        ("campaigns/c/xcalibration-report.json", False, False),
        ("campaigns/c/other/labels.jsonl", False, False),
    ],
)
def test_labels_and_report_paths(path: str, labels: bool, report: bool) -> None:
    assert (is_labels_path(path), is_calibration_report_path(path)) == (labels, report)


def test_replace_moves_items_born_from_the_old_batch(migrated: Path, tmp_path: Path) -> None:
    root = tmp_path / "bench"
    write_judge(root, "opus")
    assert _import(root) == 0
    ((old_id,),) = _rows(migrated, "SELECT id FROM import_batch")
    assert _rows(migrated, "SELECT DISTINCT import_batch_id FROM item") == [(old_id,)]
    _rewrite_opus(root, KEYS[:1])

    assert _import(root, "--replace") == 0
    ((new_id,),) = _rows(migrated, "SELECT id FROM import_batch")
    assert new_id != old_id
    assert _rows(migrated, "SELECT DISTINCT import_batch_id FROM item") == [(new_id,)]
    assert _rows(migrated, "SELECT count(*) FROM item") == [(3,)]
    assert _rows(migrated, "SELECT item_key FROM verdict") == [(KEYS[0],)]

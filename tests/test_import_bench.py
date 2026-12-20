"""``evaldojo import bench`` de bout en bout sur une base migrée (story 8.3)."""

from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
from contextlib import closing
from pathlib import Path

import pytest

import evaldojo.cli as cli
from evaldojo.adapters.ingest.git_repo import GitAncestry
from evaldojo.app.ingest.bench import REPLAY_SKIPPED
from tests.bench_fixture import (
    BENCH_COMMIT,
    CAMPAIGN,
    KEYS,
    line_v1,
    line_v2,
    manifest,
    write_folder,
    write_judge,
)

REPLAYS = ("opus-replay", "opus-replay-2", "opus-replay-3")
WHOLE_JUDGES = ("gemini-decision-replay-start", "gemini-decision-replay-end", "nouveau-juge")


def _rows(database: Path, sql: str) -> list[tuple]:
    with closing(sqlite3.connect(database)) as connection:
        return connection.execute(sql).fetchall()


def _import(bench: Path, *extra: str, commit: str = BENCH_COMMIT) -> int:
    return cli.main(
        [
            "import",
            "bench",
            "--campaign",
            CAMPAIGN,
            "--bench-commit",
            commit,
            "--data",
            str(bench),
            *extra,
        ]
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
    write_folder(
        root,
        "opus-rationale",
        [line_v2(KEYS[0]), line_v2(KEYS[1], verdict=False), line_v2(KEYS[2], verdict="oui")],
    )
    for judge in (*REPLAYS, *WHOLE_JUDGES):
        write_judge(root, judge)
    return root


def test_campaign_import_writes_one_batch_per_judge(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _import(bench) == 0
    out = capsys.readouterr().out

    batches = _rows(
        migrated,
        "SELECT relative_path, status, accepted, refused, reasons, warnings, kind, "
        "campaign_id, bench_commit FROM import_batch ORDER BY relative_path",
    )
    judges = ["opus", "opus-rationale", *WHOLE_JUDGES]
    assert sorted(row[0] for row in batches) == sorted(
        f"campaigns/{CAMPAIGN}/judgment-{judge}" for judge in judges
    )
    assert {row[1] for row in batches} == {"committed"}
    assert {row[6:] for row in batches} == {("bench", CAMPAIGN, BENCH_COMMIT)}
    by_path = {row[0].rsplit("/", 1)[1]: row for row in batches}
    assert by_path["judgment-opus"][2:6] == (3, 0, "[]", "[]")
    assert by_path["judgment-opus-rationale"][2:5] == (
        2,
        1,
        '["ligne 3 : verdict hors table : \\"oui\\""]',
    )

    manifests = _rows(
        migrated, "SELECT judge_id, manifest_hash, import_batch_id FROM judgment_manifest"
    )
    assert sorted(row[0] for row in manifests) == sorted(judges)

    verdicts = _rows(
        migrated,
        "SELECT v.judge_id, v.origin, v.role, v.replay_index, v.replay_group, "
        "v.judgment_manifest_id = m.id, v.import_batch_id = m.import_batch_id "
        "FROM verdict v JOIN judgment_manifest m ON m.id = v.judgment_manifest_id",
    )
    assert len(verdicts) == 3 * 4 + 2
    for judge_id, origin, role, replay_index, replay_group, same_manifest, same_batch in verdicts:
        assert (origin, role, replay_index, replay_group) == ("bench_import", "A", 0, judge_id)
        assert same_manifest and same_batch
    # CAP-8 : un juge jamais vu entre au rôle A, et les suffixes non-rejeu gardent l'id entier.
    assert {row[0] for row in verdicts} == set(judges)

    # AD-19 : les items naissent des lignes, une fois chacun, clé brute.
    assert _rows(migrated, "SELECT dataset_id, item_key FROM item ORDER BY item_key") == [
        (CAMPAIGN, key) for key in sorted(KEYS)
    ]
    assert _rows(migrated, "SELECT id, kind FROM dataset") == [(CAMPAIGN, "bench")]

    for replay in REPLAYS:
        assert f"judgment-{replay} : sauté, 0 acceptée(s), 0 refusée(s)" in out
    assert out.count(f"  avertissement : {REPLAY_SKIPPED}") == 3
    assert "judgment-opus : importé, 3 acceptée(s), 0 refusée(s)" in out
    assert '  refus : ligne 3 : verdict hors table : "oui"' in out


def test_replay_warning_is_the_exact_contract_text() -> None:
    assert REPLAY_SKIPPED == "rejeu : pris en charge par CAP-10"


def test_refused_folder_writes_no_line_and_others_continue(
    migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "bench"
    write_judge(root, "aaa-bon")
    write_folder(root, "mauvais", [line_v1(judge_id="mauvais")], manifest("mauvais", campaign="x"))
    write_judge(root, "zzz-bon")

    assert _import(root) == 1
    out = capsys.readouterr().out

    batches = _rows(
        migrated, "SELECT relative_path, status, accepted, refused, reasons FROM import_batch"
    )
    failed = [row for row in batches if row[1] == "failed"]
    assert len(batches) == 3
    assert failed == [
        (
            f"campaigns/{CAMPAIGN}/judgment-mauvais",
            "failed",
            0,
            1,
            json.dumps(
                [f"campagne du manifeste « x » différente de la campagne demandée « {CAMPAIGN} »"],
                ensure_ascii=False,
            ),
        )
    ]
    assert _rows(migrated, "SELECT DISTINCT judge_id FROM verdict ORDER BY judge_id") == [
        ("aaa-bon",),
        ("zzz-bon",),
    ]
    assert (
        _rows(migrated, "SELECT judge_id FROM judgment_manifest WHERE judge_id = 'mauvais'") == []
    )
    assert "judgment-mauvais : refusé, 0 acceptée(s), 1 refusée(s)" in out


def test_unencodable_string_is_refused_before_the_database(
    migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Un substitut isolé (``\\ud800``) ferait échouer SQLite hors de tout lot."""
    root = tmp_path / "bench"
    write_folder(
        root,
        "aaa-rationale",
        [
            line_v2(KEYS[0], judge_id="aaa-rationale"),
            json.dumps(line_v2(KEYS[1], judge_id="aaa-rationale", rationale="\ud800")),
        ],
        manifest("aaa-rationale"),
    )
    write_judge(root, "zzz-bon")

    assert _import(root) == 0
    assert _rows(
        migrated, "SELECT judge_id, count(*) FROM verdict GROUP BY judge_id ORDER BY judge_id"
    ) == [("aaa-rationale", 1), ("zzz-bon", 3)]
    assert "chaîne non encodable en UTF-8" in capsys.readouterr().out


def test_second_run_is_refused_by_the_database_without_duplicates(
    migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Sans la politique de réimport (8.5), une seconde passe échoue proprement."""
    root = tmp_path / "bench"
    write_judge(root, "opus")
    assert _import(root) == 0
    assert _import(root) == 1
    statuses = _rows(migrated, "SELECT status, reasons FROM import_batch ORDER BY created_at")
    assert [row[0] for row in statuses] == ["committed", "failed"]
    assert "écriture refusée par la base, lot annulé" in statuses[1][1]
    assert _rows(migrated, "SELECT count(*) FROM verdict") == [(3,)]
    assert _rows(migrated, "SELECT count(*) FROM judgment_manifest") == [(1,)]
    assert "judgment-opus : refusé" in capsys.readouterr().out


def test_import_needs_a_migrated_database(
    data_dir: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_judge(tmp_path / "bench", "opus")
    assert _import(tmp_path / "bench") == 1
    assert "evaldojo migrate" in capsys.readouterr().err


def test_missing_campaign_or_empty_campaign_is_an_error(
    migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert _import(tmp_path / "rien") == 1
    assert "Dossier de campagne introuvable" in capsys.readouterr().err
    (tmp_path / "vide" / "campaigns" / CAMPAIGN).mkdir(parents=True)
    assert _import(tmp_path / "vide") == 1
    assert "Aucun dossier judgment-<juge>/" in capsys.readouterr().err


def test_import_bench_requires_its_options(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exit_info:
        cli.main(["import", "bench", "--campaign", CAMPAIGN])
    assert exit_info.value.code == 2
    assert "--bench-commit" in capsys.readouterr().err


# --- --bench-repo : avertissement, jamais refus ---------------------------------------------

GIT = shutil.which("git")
needs_git = pytest.mark.skipif(GIT is None, reason="git absent")


def _git(repo: Path, *args: str) -> str:
    assert GIT is not None
    result = subprocess.run(
        [GIT, "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.org", *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


@pytest.fixture
def repo(tmp_path: Path) -> tuple[Path, str, str]:
    """Dépôt à deux commits : ``(chemin, premier, second)``."""
    path = tmp_path / "repo"
    path.mkdir()
    _git(path, "init", "-q")
    _git(path, "commit", "-q", "--allow-empty", "--no-gpg-sign", "-m", "un")
    first = _git(path, "rev-parse", "HEAD")
    _git(path, "commit", "-q", "--allow-empty", "--no-gpg-sign", "-m", "deux")
    return path, first, _git(path, "rev-parse", "HEAD")


@needs_git
def test_git_ancestry(repo: tuple[Path, str, str]) -> None:
    path, first, second = repo
    ancestry = GitAncestry(path)
    assert ancestry.ancestry_problem(first, second) is None
    assert ancestry.ancestry_problem(first, first) is None
    assert ancestry.ancestry_problem(second, first) == (
        f"code_commit {second} n'est pas un ancêtre de bench_commit {first}"
    )
    unknown = ancestry.ancestry_problem("deadbeef", second)
    assert unknown is not None
    assert unknown.startswith("ascendance de code_commit deadbeef non vérifiée : ")
    assert ancestry.ancestry_problem("--help", second) == (
        "commit illisible : '--help', ascendance non vérifiée"
    )


def test_missing_git_is_a_warning(tmp_path: Path) -> None:
    ancestry = GitAncestry(tmp_path, git=str(tmp_path / "git-introuvable"))
    assert ancestry.ancestry_problem("abc1234", "abc1234") == (
        "git introuvable : ascendance de code_commit non vérifiée"
    )


@needs_git
def test_bench_repo_warns_but_never_refuses(
    migrated: Path,
    tmp_path: Path,
    repo: tuple[Path, str, str],
    capsys: pytest.CaptureFixture[str],
) -> None:
    path, first, second = repo
    root = tmp_path / "bench"
    for judge, code_commit in (("ancetre", first), ("descendant", second), ("sans-commit", None)):
        document = manifest(judge)
        document["informative"]["code_commit"] = code_commit
        write_folder(root, judge, [line_v1(judge_id=judge)], document)

    assert _import(root, "--bench-repo", str(path), commit=first) == 0
    out = capsys.readouterr().out

    rows = dict(
        _rows(
            migrated,
            "SELECT relative_path, warnings FROM import_batch WHERE status = 'committed'",
        )
    )
    prefix = f"campaigns/{CAMPAIGN}/judgment-"
    assert json.loads(rows[prefix + "ancetre"]) == []
    assert json.loads(rows[prefix + "descendant"]) == [
        f"code_commit {second} n'est pas un ancêtre de bench_commit {first}"
    ]
    assert json.loads(rows[prefix + "sans-commit"]) == [
        "code_commit nul : ascendance non vérifiable"
    ]
    assert _rows(migrated, "SELECT count(*) FROM verdict") == [(3,)]
    assert "  avertissement : code_commit nul : ascendance non vérifiable" in out

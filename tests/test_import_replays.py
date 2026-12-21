"""Import des rejeux du banc au rang N, ``verdicts_for_metrics`` et ``replay_passes``
(story 10.1, AD-7, AD-9, AD-15, AD-21)."""

from __future__ import annotations

import json
from collections.abc import Iterator
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

import evaldojo.cli as cli
from evaldojo.adapters.db.engine import create_db_engine
from evaldojo.adapters.db.measure_reader import SqlMeasureReader
from evaldojo.adapters.ingest.bench import ManifestJudge, instrument_prompt_hash
from evaldojo.domain.measure import InstrumentKey
from evaldojo.domain.metrics import Pass, test_retest_noise
from tests.bench_fixture import (
    BENCH_COMMIT,
    CAMPAIGN,
    KEYS,
    MODEL,
    SET_HASH,
    line_v1,
    manifest,
    write_folder,
    write_judge,
)
from tests.calibration_fixture import (
    label_line,
    report,
    rows,
    run_import,
    write_labels,
    write_report,
)

OTHER_COMMIT = "9f8e7d6"
RUBRIC = f"pilot-set@{SET_HASH}"
PREFIX = f"campaigns/{CAMPAIGN}/judgment-"


def _key(document: dict[str, Any]) -> InstrumentKey:
    judge = ManifestJudge.model_validate(document["blocking"]["judge"], strict=True)
    return InstrumentKey(MODEL, instrument_prompt_hash(judge), RUBRIC)


def _write_pass(root: Path, judge_id: str, flips: frozenset[int] = frozenset()) -> None:
    """Un passage sur les 3 items ; les rangs de ``flips`` ont le verdict ``false``."""
    lines = [line_v1(key, judge_id, verdict=n not in flips) for n, key in enumerate(KEYS)]
    write_folder(root, judge_id, lines)


def _judgment_warnings(database: Path) -> dict[str, list[str]]:
    """Avertissements des lots de jugement, par nom de dossier."""
    found = rows(
        database,
        f"SELECT relative_path, warnings FROM import_batch WHERE relative_path LIKE '{PREFIX}%'",
    )
    return {path.removeprefix(PREFIX): json.loads(warnings) for path, warnings in found}


def _complete(root: Path) -> None:
    write_labels(root, [label_line(KEYS[0], True, "anael")])
    write_report(root, report())


@pytest.fixture
def migrated(data_dir: Path, capsys: pytest.CaptureFixture[str]) -> Path:
    assert cli.main(["migrate"]) == 0
    capsys.readouterr()
    return data_dir / "evaldojo.sqlite3"


@pytest.fixture
def reader(migrated: Path) -> Iterator[SqlMeasureReader]:
    engine = create_db_engine(migrated)
    yield SqlMeasureReader(engine)
    engine.dispose()


@pytest.fixture
def bench(tmp_path: Path) -> Path:
    """``opus`` et trois rejeux aux manifestes égaux ; deux rejeux diffèrent sur un item."""
    root = tmp_path / "bench"
    _write_pass(root, "opus")
    _write_pass(root, "opus-replay")
    _write_pass(root, "opus-replay-2", frozenset({0}))
    _write_pass(root, "opus-replay-3", frozenset({0, 1}))
    _complete(root)
    return root


def test_replays_are_imported_under_their_base_judge_at_their_rank(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run_import(bench) == 0
    out = capsys.readouterr().out

    assert rows(
        migrated,
        "SELECT judge_id, replay_index, replay_group, count(*) FROM verdict "
        "GROUP BY judge_id, replay_index, replay_group ORDER BY replay_index",
    ) == [
        ("opus", 0, "opus", 3),
        ("opus", 1, "opus-replay", 3),
        ("opus", 2, "opus-replay-2", 3),
        ("opus", 3, "opus-replay-3", 3),
    ]
    # Un lot et un manifeste par dossier ; le manifeste garde l'identifiant du dossier.
    assert rows(migrated, "SELECT relative_path, status FROM import_batch ORDER BY created_at") == [
        (f"{PREFIX}opus", "committed"),
        (f"{PREFIX}opus-replay", "committed"),
        (f"{PREFIX}opus-replay-2", "committed"),
        (f"{PREFIX}opus-replay-3", "committed"),
        ("calibration/labels.jsonl", "committed"),
        (f"campaigns/{CAMPAIGN}/calibration-report.json", "committed"),
    ]
    assert set(map(tuple, _judgment_warnings(migrated).values())) == {()}
    assert sorted(rows(migrated, "SELECT judge_id FROM judgment_manifest")) == [
        ("opus",),
        ("opus-replay",),
        ("opus-replay-2",),
        ("opus-replay-3",),
    ]
    # AD-9 : juge de base, rejeux par rang croissant, étiquettes, puis rapport.
    order = [
        "judgment-opus : importé",
        "judgment-opus-replay : importé",
        "judgment-opus-replay-2 : importé",
        "judgment-opus-replay-3 : importé",
        "calibration/labels.jsonl : importé",
        f"campaigns/{CAMPAIGN}/calibration-report.json : importé",
    ]
    positions = [out.index(text) for text in order]
    assert positions == sorted(positions)
    assert "CAP-10" not in out and "avertissement : rejeu" not in out


def test_replay_folders_count_in_the_complete_campaign(
    migrated: Path, bench: Path, reader: SqlMeasureReader
) -> None:
    (bench / "campaigns" / CAMPAIGN / "judgment-opus-replay-2" / "manifest.json").unlink()
    assert run_import(bench) == 1
    # Le rejeu refusé (lot failed) rend la campagne incomplète à ce commit.
    assert rows(
        migrated, f"SELECT status FROM import_batch WHERE relative_path = '{PREFIX}opus-replay-2'"
    ) == [("failed",)]
    assert reader.latest_complete_commit(CAMPAIGN) is None

    (bench / "campaigns" / CAMPAIGN / "judgment-opus-replay-2" / "manifest.json").write_text(
        json.dumps(manifest("opus-replay-2")), encoding="utf-8"
    )
    assert run_import(bench) == 0  # rejeu corrigé : nouveau lot committed
    complete = reader.latest_complete_commit(CAMPAIGN)
    assert complete is not None and complete.bench_commit == BENCH_COMMIT


def _few(base: str, count: int) -> str:
    return (
        f"écart au protocole : « {base} » a moins de 3 rejeux rangés à son rang ({count}), "
        "bruit de test-retest non mesuré"
    )


@pytest.mark.parametrize("replays", [0, 1, 2])
def test_fewer_than_three_replays_is_a_protocol_warning_not_a_refusal(
    migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str], replays: int
) -> None:
    root = tmp_path / "bench"
    _write_pass(root, "gemini")
    names = ("gemini-replay", "gemini-replay-2")[:replays]
    for name in names:
        _write_pass(root, name)
    write_judge(root, "sans-rejeu")
    assert run_import(root) == 0

    warnings = _judgment_warnings(migrated)
    out = capsys.readouterr().out
    if replays == 0:
        # Décision d'Anaël : un juge sans aucun rejeu n'est pas un écart au protocole.
        assert set(map(tuple, warnings.values())) == {()}
        assert "écart au protocole" not in out
    else:
        # Signalé une fois, sur le dernier dossier du juge, quand le compte est connu.
        expected = _few("gemini", replays)
        assert warnings == {"gemini": [], "sans-rejeu": [], **{n: [] for n in names[:-1]}} | {
            names[-1]: [expected]
        }
        assert out.count(f"  avertissement : {expected}") == 1
    assert rows(migrated, "SELECT count(*) FROM verdict WHERE judge_id = 'gemini'") == [
        (3 * (replays + 1),)
    ]


def test_protocol_counts_ranked_replays_not_folders(
    migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Trois dossiers de rejeu, mais un mis à part (autre clé) et un refusé : un seul rejeu
    rangé, donc écart au protocole (le bruit vaudra ``None``)."""
    root = tmp_path / "bench"
    _write_pass(root, "opus")
    other = manifest("opus-replay")
    other["blocking"]["judge"]["settings"]["max_attempts"] = 5
    write_folder(root, "opus-replay", [line_v1(key, "opus-replay") for key in KEYS], other)
    _write_pass(root, "opus-replay-2")
    _write_pass(root, "opus-replay-3")
    (root / "campaigns" / CAMPAIGN / "judgment-opus-replay-3" / "manifest.json").unlink()

    assert run_import(root) == 1  # le rejeu 3 est refusé (lot failed)
    expected = _few("opus", 1)
    assert expected in _judgment_warnings(migrated)["opus-replay-3"]
    assert f"  avertissement : {expected}" in capsys.readouterr().out


def test_replay_with_another_instrument_key_is_a_separate_judge(
    migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "bench"
    _write_pass(root, "opus")
    other = manifest("opus-replay")
    other["blocking"]["judge"]["settings"]["max_attempts"] = 5
    write_folder(root, "opus-replay", [line_v1(key, "opus-replay") for key in KEYS], other)
    _write_pass(root, "opus-replay-2")

    assert run_import(root) == 0
    out = capsys.readouterr().out

    assert rows(
        migrated,
        "SELECT judge_id, replay_index, replay_group, count(*) FROM verdict "
        "GROUP BY judge_id, replay_index, replay_group ORDER BY judge_id, replay_index",
    ) == [
        ("opus", 0, "opus", 3),
        ("opus", 2, "opus-replay-2", 3),
        ("opus-replay", 0, "opus-replay", 3),
    ]
    original, replay = _key(manifest("opus")), _key(other)
    assert original != replay
    expected = (
        f"rejeu importé comme juge à part : clé d'instrument du rejeu ({MODEL}, {replay[1]}, "
        f"{RUBRIC}) différente de celle de l'original « opus » ({MODEL}, {original[1]}, {RUBRIC})"
    )
    warnings = dict(rows(migrated, "SELECT relative_path, warnings FROM import_batch"))
    assert json.loads(warnings[f"{PREFIX}opus-replay"]) == [expected]
    # Un seul rejeu rangé sous « opus » : écart au protocole, sur son dernier dossier.
    assert json.loads(warnings[f"{PREFIX}opus-replay-2"]) == [_few("opus", 1)]
    assert f"  avertissement : {expected}" in out


def test_replay_without_imported_original_is_a_separate_judge(
    migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "bench"
    _write_pass(root, "opus")
    assert run_import(root, commit=OTHER_COMMIT) == 0  # original importé sous un autre commit
    (root / "campaigns" / CAMPAIGN / "judgment-opus" / "manifest.json").unlink()
    _write_pass(root, "opus-replay-3")
    capsys.readouterr()

    assert run_import(root) == 1  # l'original de ce commit est refusé (manifeste absent)
    out = capsys.readouterr().out
    assert rows(
        migrated,
        f"SELECT judge_id, replay_index, replay_group FROM verdict "
        f"WHERE bench_commit = '{BENCH_COMMIT}' GROUP BY judge_id",
    ) == [("opus-replay-3", 0, "opus-replay-3")]
    expected = (
        f"rejeu importé comme juge à part : original « opus » absent ou sans verdict importé "
        f"au commit {BENCH_COMMIT} (clé d'instrument du rejeu ({MODEL}, {_key(manifest())[1]}, "
        f"{RUBRIC}), clé de l'original : aucune)"
    )
    # Lot de BENCH_COMMIT ; aucun rejeu rangé sous « opus » : écart au protocole aussi.
    assert _judgment_warnings(migrated)["opus-replay-3"] == [expected, _few("opus", 0)]
    assert f"  avertissement : {expected}" in out


def test_replay_imported_before_its_original_is_flagged_then_ranked_by_replace(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Original refusé au premier import, repris ensuite : ses rejeux, importés à part, le
    restent à la relance (même sha256) avec un avertissement ; ``--replace`` les range."""
    original = bench / "campaigns" / CAMPAIGN / "judgment-opus" / "manifest.json"
    saved = original.read_text(encoding="utf-8")
    original.unlink()
    assert run_import(bench) == 1
    failed = rows(migrated, f"SELECT id FROM import_batch WHERE relative_path = '{PREFIX}opus'")
    original.write_text(saved, encoding="utf-8")
    assert cli.main(["import", "--retry", failed[0][0], "--data", str(bench)]) == 0
    capsys.readouterr()

    assert run_import(bench) == 0
    out = capsys.readouterr().out
    for name in ("opus-replay", "opus-replay-2", "opus-replay-3"):
        assert f"judgment-{name} : ignoré (déjà importé" in out
    apart = "  avertissement : " + (
        "rejeu resté juge à part alors que son original « opus » est maintenant importé avec "
        "la même clé d'instrument : relancez avec --replace pour le ranger à son rang"
    )
    assert out.count(apart) == 3
    assert rows(migrated, "SELECT count(*) FROM verdict WHERE judge_id = 'opus'") == [(3,)]

    assert run_import(bench, "--replace") == 0
    out = capsys.readouterr().out
    assert apart not in out and "écart au protocole" not in out
    assert rows(
        migrated,
        "SELECT judge_id, replay_index, count(*) FROM verdict GROUP BY judge_id, replay_index",
    ) == [("opus", 0, 3), ("opus", 1, 3), ("opus", 2, 3), ("opus", 3, 3)]
    assert run_import(bench) == 0  # plus rien à ranger ni à signaler
    out = capsys.readouterr().out
    assert apart not in out and "avertissement : rejeu" not in out
    assert "écart au protocole" not in out


def test_missing_rank_is_imported_without_rank_warning(
    migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "bench"
    _write_pass(root, "x")
    _write_pass(root, "x-replay-3")
    _write_pass(root, "x-replay-10")
    _write_pass(root, "x-replay")
    assert run_import(root) == 0
    out = capsys.readouterr().out
    assert rows(
        migrated,
        "SELECT DISTINCT judge_id, replay_index, replay_group FROM verdict ORDER BY replay_index",
    ) == [("x", 0, "x"), ("x", 1, "x-replay"), ("x", 3, "x-replay-3"), ("x", 10, "x-replay-10")]
    # Rang numérique, pas lexical : -replay-10 après -replay-3.
    assert out.index("judgment-x-replay-3 :") < out.index("judgment-x-replay-10 :")
    assert _judgment_warnings(migrated) == {
        name: [] for name in ("x", "x-replay", "x-replay-3", "x-replay-10")
    }
    assert "avertissement : rejeu" not in out and "écart au protocole" not in out


@pytest.mark.parametrize(
    "judge_id", ["gemini-decision-replay-start", "gemini-decision-replay-end", "x-replay-abc"]
)
def test_other_suffixes_keep_the_whole_identifier(
    migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str], judge_id: str
) -> None:
    root = tmp_path / "bench"
    _write_pass(root, judge_id.split("-replay")[0])
    _write_pass(root, judge_id)
    assert run_import(root) == 0
    assert rows(
        migrated,
        f"SELECT DISTINCT judge_id, replay_index, replay_group FROM verdict "
        f"WHERE replay_group = '{judge_id}'",
    ) == [(judge_id, 0, judge_id)]
    assert all(warnings == [] for warnings in _judgment_warnings(migrated).values())
    assert "avertissement : rejeu" not in capsys.readouterr().out


def test_second_run_adds_no_line_and_says_so(
    migrated: Path, bench: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run_import(bench) == 0
    capsys.readouterr()
    assert run_import(bench) == 0
    out = capsys.readouterr().out
    assert rows(migrated, "SELECT count(*) FROM verdict") == [(12,)]
    assert rows(migrated, "SELECT count(*) FROM import_batch") == [(6,)]
    for name in ("opus", "opus-replay", "opus-replay-2", "opus-replay-3"):
        assert f"judgment-{name} : ignoré (déjà importé" in out


# --- Fonctions de dépôt : verdicts_for_metrics et replay_passes -----------------------------


def test_verdicts_for_metrics_reads_only_the_original(
    bench: Path, reader: SqlMeasureReader
) -> None:
    assert reader.verdicts_for_metrics(CAMPAIGN, judge_id="opus") == []  # rien d'importé
    assert run_import(bench) == 0
    verdicts = reader.verdicts_for_metrics(CAMPAIGN, judge_id="opus")
    assert [(v.item_key, v.replay_index, v.value) for v in verdicts] == [
        (key, 0, "true") for key in sorted(KEYS)
    ]
    assert {v.replay_group for v in verdicts} == {"opus"}
    assert reader.verdicts_for_metrics(CAMPAIGN, BENCH_COMMIT, judge_id="opus") == verdicts
    assert reader.verdicts_for_metrics(CAMPAIGN, OTHER_COMMIT, judge_id="opus") == []
    assert reader.verdicts_for_metrics(CAMPAIGN, judge_id="opus-replay") == []


def test_verdicts_for_metrics_defaults_to_the_latest_complete_commit(
    bench: Path, reader: SqlMeasureReader
) -> None:
    assert run_import(bench) == 0
    (bench / "campaigns" / CAMPAIGN / "calibration-report.json").unlink()
    _write_pass(bench, "opus-replay-4")
    # Commit plus récent mais incomplet (sans rapport) : le défaut reste BENCH_COMMIT.
    assert run_import(bench, commit=OTHER_COMMIT) == 0
    assert len(reader.verdicts_for_metrics(CAMPAIGN, OTHER_COMMIT, judge_id="opus")) == 3
    defaults = reader.replay_passes(CAMPAIGN, judge_id="opus")
    assert sorted(defaults) == [0, 1, 2, 3]
    assert sorted(reader.replay_passes(CAMPAIGN, OTHER_COMMIT, judge_id="opus")) == [0, 1, 2, 3, 4]
    assert {v.bench_commit for v in reader.verdicts_for_metrics(CAMPAIGN, judge_id="opus")} == {
        BENCH_COMMIT
    }


def test_replay_passes_feed_test_retest_noise(bench: Path, reader: SqlMeasureReader) -> None:
    assert reader.replay_passes(CAMPAIGN, judge_id="opus") == {}
    assert run_import(bench) == 0
    passes = reader.replay_passes(CAMPAIGN, judge_id="opus")
    key = _key(manifest())
    assert sorted(passes) == [0, 1, 2, 3]
    assert passes[0] == Pass(key, dict.fromkeys(KEYS, "true"))
    assert passes[3] == Pass(key, {KEYS[0]: "false", KEYS[1]: "false", KEYS[2]: "true"})

    noise = test_retest_noise(passes)
    assert noise is not None
    # Paires (0,1) (0,2) (0,3) (1,2) (1,3) (2,3) : 0, 1, 2, 1, 2, 1 verdicts différents.
    assert noise.differing_per_pair == (0, 1, 2, 1, 2, 1)
    assert noise.value == Fraction(2, 3)
    assert (noise.n_replays, noise.n_items, noise.unstable_units) == (3, 3, 2)

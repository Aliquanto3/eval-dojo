"""Bruit de test-retest (story 10.2) : AD-14, AD-15, AR-N1 à AR-N4."""

from __future__ import annotations

import os
import tomllib
from collections.abc import Iterator, Mapping
from fractions import Fraction
from pathlib import Path

import pytest

import evaldojo.cli as cli
from evaldojo.adapters.db.engine import create_db_engine
from evaldojo.adapters.db.measure_reader import SqlMeasureReader
from evaldojo.adapters.json_logging import close_logging
from evaldojo.domain.metrics import InstrumentKeyMismatchError, Noise, Pass, test_retest_noise
from tests.bench_fixture import BENCH_COMMIT, CAMPAIGN, KEYS, line_v1, manifest, write_folder

ROOT = Path(__file__).resolve().parents[1]
KEY = ("model", "hash", "rubric")

# Vecteurs de verdicts (original, rejeu 1, 2, 3) des 18 unités instables : 0 = « false »,
# 1 = « true ». Choisis pour que les 6 paires diffèrent de 9, 10, 10, 9, 9 et 12 verdicts.
UNSTABLE_PATTERNS = {
    (0, 0, 0, 1): 4,
    (0, 0, 1, 0): 4,
    (0, 0, 1, 1): 1,
    (0, 1, 0, 0): 2,
    (0, 1, 0, 1): 2,
    (0, 1, 1, 0): 2,
    (0, 1, 1, 1): 3,
}
N_ITEMS = 875


def _label(bit: int) -> str:
    return "true" if bit else "false"


def synthetic_passes(key: object = KEY) -> dict[int, Pass]:
    rows: list[tuple[int, ...]] = []
    for pattern, count in UNSTABLE_PATTERNS.items():
        rows += [pattern] * count
    rows += [(1, 1, 1, 1)] * 800 + [(0, 0, 0, 0)] * (N_ITEMS - len(rows) - 800)
    assert len(rows) == N_ITEMS
    return {
        rank: Pass(key, {f"item-{i:04d}": _label(row[rank]) for i, row in enumerate(rows)})
        for rank in range(4)
    }


def test_synthetic_fixture_matches_the_reference_numbers() -> None:
    noise = test_retest_noise(synthetic_passes())
    assert noise is not None
    assert noise.differing_per_pair == (9, 10, 10, 9, 9, 12)
    assert noise.value == Fraction(12, 875)
    assert noise.mean_differing == Fraction(59, 6)
    assert round(float(noise.mean_differing), 1) == 9.8  # 59/6 arrondi (SPEC : 9,8)
    assert noise.unstable_units == 18
    assert (noise.n_replays, noise.n_items, noise.n_pairs, noise.n_invalid_excluded) == (
        3,
        875,
        6,
        0,
    )


def test_value_is_frozen_in_packs() -> None:
    reference = tomllib.loads(
        (ROOT / "packs" / "reference-values.toml").read_text(encoding="utf-8")
    )
    frozen = reference["test_retest_noise"]["opus"]
    noise = test_retest_noise(synthetic_passes())
    assert noise is not None
    assert noise.value == Fraction(frozen["numerator"], frozen["denominator"])
    assert list(noise.differing_per_pair) == frozen["differing_per_pair"]
    assert noise.mean_differing == Fraction(frozen["mean_differing"])
    assert noise.unstable_units == frozen["unstable_units"]
    assert (noise.n_replays, noise.n_pairs, noise.n_items) == (
        frozen["n_replays"],
        frozen["n_pairs"],
        frozen["denominator"],
    )


@pytest.mark.parametrize("replays", [0, 1, 2])
def test_fewer_than_three_replays_gives_none(replays: int) -> None:
    passes = synthetic_passes()
    assert test_retest_noise({rank: passes[rank] for rank in range(replays + 1)}) is None


def test_the_original_is_not_counted_as_a_replay() -> None:
    passes = synthetic_passes()
    assert test_retest_noise({rank: passes[rank] for rank in (0, 1, 2)}) is None
    with pytest.raises(ValueError, match="original"):
        test_retest_noise({1: passes[1], 2: passes[2], 3: passes[3]})


def test_missing_replay_rank_does_not_block() -> None:
    passes = synthetic_passes()
    noise = test_retest_noise({0: passes[0], 1: passes[1], 3: passes[2], 7: passes[3]})
    assert noise is not None
    assert noise.n_replays == 3


def test_invalid_in_one_pass_is_excluded_from_every_pair() -> None:
    passes = synthetic_passes()
    verdicts = dict(passes[2].verdicts)
    # Un item stable et un item instable deviennent invalid dans ce seul passage.
    verdicts["item-0800"] = "invalid"
    verdicts["item-0000"] = "invalid"
    changed = {**passes, 2: Pass(KEY, verdicts)}
    noise = test_retest_noise(changed)
    assert noise is not None
    assert noise.n_items == 873
    assert noise.n_invalid_excluded == 2
    # item-0000 (0, 0, 0, 1) est retiré de toutes les paires : celles qui le comptaient perdent 1.
    assert noise.differing_per_pair == (9, 10, 9, 9, 8, 11)
    assert noise.unstable_units == 17
    assert noise.value == Fraction(11, 873)


def test_items_missing_from_a_pass_are_not_common() -> None:
    passes = synthetic_passes()
    verdicts = dict(passes[3].verdicts)
    del verdicts["item-0874"]
    noise = test_retest_noise({**passes, 3: Pass(KEY, verdicts)})
    assert noise is not None
    assert noise.n_items == 874
    assert noise.n_invalid_excluded == 0


def test_metric_uses_the_max_absolute_difference() -> None:
    def share_true(verdicts: dict[str, object]) -> float:
        return sum(v == "true" for v in verdicts.values()) / len(verdicts)

    noise = test_retest_noise(synthetic_passes(), metric=share_true)
    assert noise is not None
    true_counts = [800 + sum(row[rank] for row in _unstable_rows()) for rank in range(4)]
    expected = (max(true_counts) - min(true_counts)) / N_ITEMS
    assert isinstance(noise.value, float)
    assert noise.value == pytest.approx(expected)
    assert expected > 0


def _unstable_rows() -> list[tuple[int, ...]]:
    return [p for p, count in UNSTABLE_PATTERNS.items() for _ in range(count)]


def test_metric_is_computed_without_excluded_items() -> None:
    seen: list[int] = []

    def size(verdicts: dict[str, object]) -> float:
        seen.append(len(verdicts))
        return 0.0

    passes = synthetic_passes()
    verdicts = dict(passes[1].verdicts)
    verdicts["item-0500"] = "invalid"
    noise = test_retest_noise({**passes, 1: Pass(KEY, verdicts)}, metric=size)
    assert noise is not None
    assert noise.value == 0.0
    assert seen == [874] * 4


def test_instrument_key_mismatch_raises_without_computing() -> None:
    passes = synthetic_passes()
    passes[2] = Pass(("model", "other-hash", "rubric"), passes[2].verdicts)
    with pytest.raises(InstrumentKeyMismatchError, match="other-hash"):
        test_retest_noise(passes)


def test_no_common_usable_item_gives_none() -> None:
    """AD-15 : sans les mêmes items dans tous les passages, le bruit n'est pas mesuré."""
    disjoint = {rank: Pass(KEY, {f"only-{rank}": "true"}) for rank in range(4)}
    assert test_retest_noise(disjoint) is None
    all_invalid = {
        rank: Pass(KEY, {"item": "invalid" if rank == 2 else "true"}) for rank in range(4)
    }
    assert test_retest_noise(all_invalid) is None


def test_pilot_reader_keeps_a_judge_and_its_replay_under_one_key(
    tmp_path: Path, data_dir: Path
) -> None:
    """La clé lue suit AD-21 : ``config_hash`` et ``id`` du juge n'y entrent pas ; le rejeu
    est donc rangé sous ``opus`` à l'import (story 10.1)."""
    write_folder(tmp_path, "opus", [line_v1(KEYS[0]), line_v1(KEYS[1], verdict=None, error="x")])
    replay = manifest("opus-replay")
    replay["blocking"]["judge"]["config_hash"] = "d" * 64
    write_folder(
        tmp_path,
        "opus-replay",
        [line_v1(KEYS[0], "opus-replay"), line_v1(KEYS[1], "opus-replay", verdict=None, error="x")],
        replay,
    )
    with _imported(tmp_path, data_dir) as reader:
        passes = reader.replay_passes(CAMPAIGN, BENCH_COMMIT, judge_id="opus")
    assert sorted(passes) == [0, 1]
    assert passes[0].verdicts == {KEYS[0]: "true", KEYS[1]: "invalid"}
    assert passes[0].verdicts == passes[1].verdicts
    assert passes[0].instrument_key == passes[1].instrument_key
    assert passes[0].instrument_key[0] == "claude-opus-5-5"
    assert passes[0].instrument_key[2] == f"pilot-set@{'5' * 64}"


def test_noise_is_a_frozen_dataclass() -> None:
    noise = test_retest_noise(synthetic_passes())
    assert isinstance(noise, Noise)
    with pytest.raises(AttributeError):
        noise.value = Fraction(0)  # type: ignore[misc]


# --- Pilote réel (données du banc non versionnées) -------------------------------------------

BENCH_DATA = os.environ.get("QUALITY_BENCH_DATA")


class _imported:
    """Base migrée sous ``data_dir``, campagne importée de ``bench`` par ``evaldojo import
    bench`` (stories 8.3 et 10.1) ; donne le lecteur dont ``replay_passes`` sort les passages."""

    def __init__(self, bench: Path, data_dir: Path) -> None:
        assert cli.main(["migrate"]) == 0
        command = ["import", "bench", "--campaign", CAMPAIGN, "--bench-commit", BENCH_COMMIT]
        assert cli.main([*command, "--data", str(bench)]) == 0
        self.engine = create_db_engine(data_dir / "evaldojo.sqlite3")

    def __enter__(self) -> SqlMeasureReader:
        return SqlMeasureReader(self.engine)

    def __exit__(self, *_: object) -> None:
        self.engine.dispose()


@pytest.fixture(scope="module")
def pilot(tmp_path_factory: pytest.TempPathFactory) -> Iterator[SqlMeasureReader]:
    """Le pilote réel importé une fois dans une base temporaire (lecture seule du banc)."""
    assert BENCH_DATA is not None
    directory = tmp_path_factory.mktemp("pilot")
    with pytest.MonkeyPatch.context() as patch:
        data_dir = directory / "data"
        patch.chdir(directory)
        patch.setenv("EVALDOJO_DATA_DIR", str(data_dir))
        try:
            with _imported(Path(BENCH_DATA), data_dir) as reader:
                yield reader
        finally:
            close_logging()


def _pilot_passes(reader: SqlMeasureReader, judge: str) -> Mapping[int, Pass]:
    return reader.replay_passes(CAMPAIGN, judge_id=judge)  # dernier commit complet (AD-7)


@pytest.mark.skipif(
    not BENCH_DATA, reason="QUALITY_BENCH_DATA non défini (campagne pilot-20261017)"
)
def test_pilot_opus_noise_is_12_over_875(pilot: SqlMeasureReader) -> None:
    assert len(pilot.verdicts_for_metrics(CAMPAIGN, judge_id="opus")) == 875
    noise = test_retest_noise(_pilot_passes(pilot, "opus"))
    assert noise is not None
    assert noise.value == Fraction(12, 875)
    assert noise.mean_differing == Fraction(59, 6)
    assert noise.unstable_units == 18


@pytest.mark.skipif(
    not BENCH_DATA, reason="QUALITY_BENCH_DATA non défini (campagne pilot-20261017)"
)
def test_pilot_gemini_decision_has_no_measured_noise(pilot: SqlMeasureReader) -> None:
    passes = _pilot_passes(pilot, "gemini-decision")
    assert sorted(passes) == [0, 1]
    assert test_retest_noise(passes) is None

"""Stabilité des juges, ``wilson``, ``disagreement`` (story 10.4) : AD-7, AD-13, AD-14, AD-15."""

from __future__ import annotations

import os
import re
import shutil
import socket
import tomllib
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

import evaldojo.cli as cli
from evaldojo.adapters.db.engine import create_db_engine
from evaldojo.adapters.db.measure_reader import SqlMeasureReader
from evaldojo.adapters.json_logging import close_logging
from evaldojo.domain.metrics import InstrumentKeyMismatchError, Pass, disagreement, wilson
from evaldojo.settings import Settings
from evaldojo.web.app import create_app
from evaldojo.web.stability import compare_judges, judge_stability
from tests.bench_fixture import CAMPAIGN, KEYS, line_v1, write_folder
from tests.calibration_fixture import label_line, report, run_import, write_labels, write_report

ROOT = Path(__file__).resolve().parents[1]
BENCH_DATA = os.environ.get("QUALITY_BENCH_DATA")


def text(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


# --- wilson ---------------------------------------------------------------------------------


def test_wilson_12_of_12_matches_frozen_reference() -> None:
    frozen = tomllib.loads((ROOT / "packs" / "reference-values.toml").read_text("utf-8"))
    reference = frozen["wilson"]["twelve_of_twelve"]
    low, high = wilson(reference["successes"], reference["n"])
    assert low == pytest.approx(reference["lower"], abs=1e-4)
    assert round(low * 100) == 76
    assert high == 1.0
    assert reference["z"] == pytest.approx(1.959963984540054)


def test_wilson_known_values_and_bounds() -> None:
    low, high = wilson(7, 875)
    assert (low, high) == pytest.approx((0.003881, 0.016421), abs=2e-5)
    assert wilson(0, 10)[0] == 0.0
    assert wilson(0, 10)[1] == pytest.approx(0.2775, abs=1e-4)
    low, high = wilson(5, 10)
    assert low + high == pytest.approx(1.0)  # symétrique autour de 0,5


@pytest.mark.parametrize(("successes", "n"), [(0, 0), (1, 0), (-1, 5), (6, 5)])
def test_wilson_rejects_impossible_counts(successes: int, n: int) -> None:
    with pytest.raises(ValueError):
        wilson(successes, n)


def test_disagreement_counts_common_items_and_skips_invalid() -> None:
    a = {"i1": "true", "i2": "false", "i3": "true", "i4": "invalid", "only-a": "true"}
    b = {"i1": "true", "i2": "true", "i3": "invalid", "i4": "false", "only-b": "false"}
    assert disagreement(a, b) == (1, 2)
    assert disagreement({}, b) == (0, 0)


# --- page -----------------------------------------------------------------------------------


def _write_pass(root: Path, judge_id: str, flips: frozenset[int] = frozenset()) -> None:
    lines = [line_v1(key, judge_id, verdict=n not in flips) for n, key in enumerate(KEYS)]
    write_folder(root, judge_id, lines)


def _complete(root: Path) -> None:
    write_labels(root, [label_line(KEYS[0], True, "anael")])
    write_report(root, report())


@pytest.fixture
def migrated(data_dir: Path, capsys: pytest.CaptureFixture[str]) -> Path:
    assert cli.main(["migrate"]) == 0
    capsys.readouterr()
    return data_dir / "evaldojo.sqlite3"


@pytest.fixture
def client(migrated: Path, settings: Settings) -> Iterator[TestClient]:
    yield TestClient(create_app(settings))


def _bench(tmp_path: Path, *, with_replays: bool = True) -> Path:
    root = tmp_path / "bench"
    _write_pass(root, "opus")
    if with_replays:
        _write_pass(root, "opus-replay")
        _write_pass(root, "opus-replay-2", frozenset({0}))
        _write_pass(root, "opus-replay-3", frozenset({0, 1}))
    _write_pass(root, "opus-rationale", frozenset({0}))
    _write_pass(root, "gemini-decision")
    if with_replays:
        _write_pass(root, "gemini-decision-replay", frozenset({2}))
    _complete(root)
    return root


@pytest.fixture
def imported(client: TestClient, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> TestClient:
    assert run_import(_bench(tmp_path)) == 0
    capsys.readouterr()
    return client


def test_page_lists_each_judge_with_replays_and_noise(imported: TestClient) -> None:
    response = imported.get(f"/campaigns/{CAMPAIGN}/stability")
    assert response.status_code == 200
    page = text(response.text)
    # opus : écart maximal entre deux passages = 2 items sur 3.
    assert "opus 3 rejeux — 2 verdicts sur 3 (66,67 points)" in page
    assert "gemini-decision non mesuré (1 rejeu sur 3 requis)" in page
    assert "opus-rationale non mesuré (0 rejeu sur 3 requis)" in page
    assert "Mesure lue : 213ff2b , importée le" in page
    assert re.search(r"importée le \d\d/\d\d/\d{4} à \d\d:\d\d UTC", page)
    assert "n'a de bruit mesuré" not in page


def test_comparison_goes_through_delta_template(imported: TestClient) -> None:
    response = imported.get(
        f"/campaigns/{CAMPAIGN}/stability", params={"a": "opus", "b": "opus-rationale"}
    )
    assert response.status_code == 200
    page = text(response.text)
    assert "1 verdicts sur 3 (33,33 points)" in page
    assert "Écart : +33,33 points" in page
    assert re.search(r"Intervalle : \+\d+,\d\d à \+\d+,\d\d points", page)
    assert "Conclusion : non interprétable — bruit non mesuré." in page
    assert "opus : bruit 2 verdicts sur 3 (66,67 points)" in page
    assert "opus-rationale : non mesuré (0 rejeu sur 3 requis)" in page
    # Le formulaire garde le choix.
    assert re.search(r'<option value="opus" selected>', response.text)


def test_comparison_error_messages(imported: TestClient) -> None:
    url = f"/campaigns/{CAMPAIGN}/stability"
    assert (
        "Choisissez deux juges pour les comparer." in imported.get(url, params={"a": "opus"}).text
    )
    assert (
        "Choisissez deux juges différents."
        in imported.get(url, params={"a": "opus", "b": "opus"}).text
    )
    unknown = imported.get(url, params={"a": "opus", "b": "<x>"})
    assert unknown.status_code == 400
    assert "Juge inconnu dans cette campagne : &lt;x&gt;." in unknown.text


def test_campaign_without_replays_says_no_noise_is_measured(
    client: TestClient, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run_import(_bench(tmp_path, with_replays=False)) == 0
    capsys.readouterr()
    page = text(client.get(f"/campaigns/{CAMPAIGN}/stability").text)
    assert (
        "Aucun juge de cette campagne n'a de bruit mesuré : "
        "tout écart y sera « non interprétable »." in page
    )
    assert "gemini-decision non mesuré (0 rejeu sur 3 requis)" in page


def test_unknown_campaign_is_a_clear_message_not_an_error(client: TestClient) -> None:
    response = client.get("/campaigns/inconnue/stability")
    assert response.status_code == 404
    assert "Aucune mesure complète pour la campagne « inconnue »" in text(response.text)


def test_incomplete_campaign_has_no_page(client: TestClient, tmp_path: Path, capsys: Any) -> None:
    root = tmp_path / "bench"
    _write_pass(root, "opus")  # ni étiquettes ni rapport : pas de commit complet
    assert run_import(root) == 0
    capsys.readouterr()
    response = client.get(f"/campaigns/{CAMPAIGN}/stability")
    assert response.status_code == 404
    assert "Aucune mesure complète" in response.text


def test_works_without_provider_keys_and_network(
    imported: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    for name in (
        "ANTHROPIC_API_KEY",
        "OPENAI_API_KEY",
        "GOOGLE_API_KEY",
        "GEMINI_API_KEY",
        "MISTRAL_API_KEY",
    ):
        monkeypatch.delenv(name, raising=False)

    real_connect = socket.socket.connect

    def refuse(self: socket.socket, address: Any) -> None:
        # Le bouclage local sert à la boucle d'événements ; tout le reste est un appel sortant.
        if not (isinstance(address, tuple) and address[0] in ("127.0.0.1", "::1")):
            raise AssertionError(f"appel réseau interdit (CAP-11) : {address!r}")
        real_connect(self, address)

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: pytest.fail("DNS interdit"))
    url = f"/campaigns/{CAMPAIGN}/stability"
    assert imported.get(url).status_code == 200
    assert imported.get(url, params={"a": "opus", "b": "opus-rationale"}).status_code == 200


# --- raisons du bruit absent, commit lu, base absente (revue) ------------------------------


def _drop(root: Path, judge_id: str) -> None:
    shutil.rmtree(root / "campaigns" / CAMPAIGN / f"judgment-{judge_id}")


class _Reader:
    """Double du port, pour les clés mêlées que l'import du banc ne laisse pas passer."""

    def __init__(self, passes: dict[int, Pass] | None) -> None:
        self.passes = passes

    def replay_passes(self, *args: Any, **kwargs: Any) -> dict[int, Pass]:
        if self.passes is None:
            raise InstrumentKeyMismatchError("rang 1 : plusieurs clés")
        return self.passes


@pytest.mark.parametrize(
    "passes",
    [
        None,  # le lecteur lève (un même rang porte plusieurs clés) : plus de 500
        {n: Pass("k" if n != 2 else "autre", {KEYS[0]: "true"}) for n in range(4)},
    ],
)
def test_mixed_instrument_keys_are_named_not_counted(passes: dict[int, Pass] | None) -> None:
    judge = judge_stability(_Reader(passes), CAMPAIGN, "213ff2b", "opus")  # type: ignore[arg-type]
    assert judge.noise is None
    assert judge.label == "non mesuré (clés d'instrument différentes entre passages)"


def test_no_common_item_across_three_replays_gives_the_real_reason(
    client: TestClient, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = _bench(tmp_path)
    for n, judge_id in enumerate(("opus-replay", "opus-replay-2", "opus-replay-3")):
        _drop(root, judge_id)
        write_folder(root, judge_id, [line_v1(KEYS[n], judge_id)])
    assert run_import(root) == 0
    capsys.readouterr()
    page = text(client.get(f"/campaigns/{CAMPAIGN}/stability").text)
    assert (
        "opus non mesuré (3 rejeux, mais aucun item exploitable commun à tous les passages)" in page
    )


def test_every_read_uses_the_commit_named_by_the_page(
    client: TestClient, migrated: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert run_import(_bench(tmp_path)) == 0
    second = tmp_path / "second"
    _write_pass(second, "opus")
    _write_pass(second, "opus-rationale", frozenset({0, 1, 2}))
    _complete(second)
    assert run_import(second, commit="bbbbbbb") == 0
    capsys.readouterr()
    engine = create_db_engine(migrated)
    try:
        reader = SqlMeasureReader(engine)
        assert reader.latest_complete_commit(CAMPAIGN).bench_commit == "bbbbbbb"  # type: ignore[union-attr]
        # Sous 213ff2b, explicitement : un seul désaccord et le bruit d'opus de ce commit,
        # alors que le dernier commit complet en a trois et aucun rejeu.
        a, b = (judge_stability(reader, CAMPAIGN, "213ff2b", j) for j in ("opus", "opus-rationale"))
        assert a.n_replays == 3
        comparison = compare_judges(reader, CAMPAIGN, "213ff2b", a, b)
        assert comparison is not None
        assert (comparison.differing, comparison.compared) == (1, 3)
    finally:
        engine.dispose()
    page = text(
        client.get(
            f"/campaigns/{CAMPAIGN}/stability", params={"a": "opus", "b": "opus-rationale"}
        ).text
    )
    assert "Mesure lue : bbbbbbb" in page
    assert "3 verdicts sur 3" in page


def test_missing_database_is_the_migrate_message_and_creates_nothing(
    data_dir: Path, settings: Settings
) -> None:
    response = TestClient(create_app(settings)).get(f"/campaigns/{CAMPAIGN}/stability")
    assert response.status_code == 503
    assert "lancez « evaldojo migrate »" in response.text
    assert not settings.database_path.exists()


def test_unmigrated_database_is_the_migrate_message(data_dir: Path, settings: Settings) -> None:
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)
    settings.database_path.touch()
    response = TestClient(create_app(settings)).get(f"/campaigns/{CAMPAIGN}/stability")
    assert response.status_code == 503
    assert "lancez « evaldojo migrate »" in response.text


# --- pilote réel ----------------------------------------------------------------------------


@pytest.fixture(scope="module")
def pilot_client(tmp_path_factory: pytest.TempPathFactory) -> Iterator[TestClient]:
    assert BENCH_DATA is not None
    directory = tmp_path_factory.mktemp("pilot")
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(directory)
        patch.setenv("EVALDOJO_DATA_DIR", str(directory / "data"))
        try:
            assert cli.main(["migrate"]) == 0
            code = cli.main(
                ["import", "bench", "--campaign", CAMPAIGN, "--bench-commit", "213ff2b"]
                + ["--data", BENCH_DATA]
            )
            assert code == 0
            yield TestClient(create_app(Settings()))
        finally:
            close_logging()


@pytest.mark.skipif(not BENCH_DATA, reason="QUALITY_BENCH_DATA non défini (pilot-20261017)")
def test_pilot_page_and_comparison(pilot_client: TestClient) -> None:
    url = f"/campaigns/{CAMPAIGN}/stability"
    page = text(pilot_client.get(url).text)
    assert "opus 3 rejeux — 12 verdicts sur 875 (1,37 point)" in page
    assert "gemini-decision non mesuré (1 rejeu sur 3 requis)" in page
    assert "213ff2b" in page
    compared = text(pilot_client.get(url, params={"a": "opus", "b": "opus-rationale"}).text)
    assert "7 verdicts sur 875 (0,80 point)" in compared
    assert "Conclusion : non interprétable — bruit non mesuré." in compared
    assert "opus : bruit 12 verdicts sur 875 (1,37 point)" in compared
    assert "opus-rationale : non mesuré" in compared

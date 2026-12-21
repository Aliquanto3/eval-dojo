"""Écart à côté de son bruit (story 10.3) : AR-N5, UX-DR1 à UX-DR3."""

from __future__ import annotations

import re
from fractions import Fraction

import pytest

from evaldojo.domain.metrics import Delta, Noise, NoiseSource, delta_with_noise
from evaldojo.web.templating import create_template_env, format_points, points_unit


def make_noise(differing: int, n_items: int = 875) -> Noise:
    return Noise(
        value=Fraction(differing, n_items),
        n_replays=3,
        n_items=n_items,
        n_pairs=6,
        differing_per_pair=(differing,) * 6,
        mean_differing=Fraction(differing),
        unstable_units=differing,
        n_invalid_excluded=0,
    )


OPUS = NoiseSource("opus", make_noise(12), 3)
RATIONALE_MISSING = NoiseSource("opus-rationale", None, 1)


def render(delta: Delta) -> str:
    return create_template_env().get_template("delta.html").render(delta=delta)


def text(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html)).strip()


def test_combination_takes_largest_noise() -> None:
    other = NoiseSource("autre", make_noise(20), 3)
    delta = delta_with_noise(Fraction(1, 10), None, None, [OPUS, other])
    assert delta.noise is other.noise
    assert delta.noise_sources == (OPUS, other)


def test_combination_none_when_one_missing() -> None:
    delta = delta_with_noise(Fraction(1, 10), None, None, [OPUS, RATIONALE_MISSING])
    assert delta.noise is None
    assert delta.status == "noise_unmeasured"


def test_combination_requires_a_judge() -> None:
    with pytest.raises(ValueError, match="au moins un juge"):
        delta_with_noise(Fraction(1), None, None, [])


def test_status_boundary_exact_for_fractions() -> None:
    noise = make_noise(12)
    equal = delta_with_noise(noise.value, None, None, [OPUS])
    below = delta_with_noise(Fraction(11, 875), None, None, [OPUS])
    negative = delta_with_noise(-noise.value, None, None, [OPUS])
    assert equal.status == "above_noise"
    assert negative.status == "above_noise"
    assert below.status == "below_noise"


def test_status_float_metric_uses_tolerance() -> None:
    metric_noise = Noise(0.1 + 0.2, 3, 10, 6, (), Fraction(0), 0, 0)
    source = NoiseSource("m", metric_noise, 3)
    assert delta_with_noise(0.3, None, None, [source]).status == "above_noise"
    assert delta_with_noise(0.29, None, None, [source]).status == "below_noise"


def test_noise_verdicts() -> None:
    assert delta_with_noise(Fraction(1), None, None, [OPUS]).noise_verdicts == 12
    assert delta_with_noise(Fraction(1), None, None, [RATIONALE_MISSING]).noise_verdicts is None


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (Fraction(12, 875), "1,37"),
        (Fraction(1, 200), "0,50"),
        (Fraction(1, 800), "0,13"),  # 0,125 arrondi half-up
        (0.06, "6,00"),
    ],
)
def test_format_points(value: Fraction | float, expected: str) -> None:
    assert format_points(value) == expected


def test_format_points_signed_uses_minus_sign() -> None:
    assert format_points(Fraction(6, 100), signed=True) == "+6,00"
    assert format_points(Fraction(-2, 100), signed=True) == "\u22122,00"


def test_above_noise() -> None:
    delta = delta_with_noise(Fraction(60, 875), Fraction(1, 100), Fraction(12, 100), [OPUS])
    out = text(render(delta))
    assert "Écart : +6,86 points" in out
    assert "Intervalle : +1,00 à +12,00 points" in out
    assert "Bruit : 12 verdicts sur 875 (1,37 point)" in out
    assert "opus : bruit 12 verdicts sur 875 (1,37 point)" in out
    assert "Conclusion : au-dessus du bruit." in out
    assert "non interprétable" not in out
    assert "absent" not in out


def test_missing_interval_uses_absent_template() -> None:
    delta = delta_with_noise(Fraction(60, 875), None, None, [OPUS])
    html = render(delta)
    assert create_template_env().get_template("absent.html").render().strip() in html
    assert "Intervalle : absent" in text(html)


def test_below_noise_gives_minimal_gap() -> None:
    delta = delta_with_noise(Fraction(7, 875), Fraction(-1, 100), Fraction(2, 100), [OPUS])
    out = text(render(delta))
    assert "Conclusion : non interprétable — écart inférieur au bruit." in out
    assert "Il faudrait au moins 12 verdicts sur 875." in out
    assert "au-dessus du bruit" not in out


def test_noise_absent() -> None:
    delta = delta_with_noise(Fraction(6, 100), None, None, [RATIONALE_MISSING])
    out = text(render(delta))
    assert "Conclusion : non interprétable — bruit non mesuré." in out
    assert "Bruit : non mesuré" in out
    assert "opus-rationale : non mesuré (1 rejeu sur 3 requis)" in out


def test_two_judges_one_unmeasured() -> None:
    delta = delta_with_noise(Fraction(8, 875), None, None, [OPUS, RATIONALE_MISSING])
    out = text(render(delta))
    assert "Conclusion : non interprétable — bruit non mesuré." in out
    assert "Écart : +0,91 point" in out
    assert "opus : bruit 12 verdicts sur 875 (1,37 point)" in out
    assert "opus-rationale : non mesuré (1 rejeu sur 3 requis)" in out


@pytest.mark.parametrize(
    ("value", "unit"),
    [
        (Fraction(12, 875), "point"),
        (Fraction(-1, 100), "point"),
        (0.019949, "point"),  # affiché 1,99
        (0.019996, "points"),  # affiché 2,00 : l'unité suit le nombre affiché
        (Fraction(2, 100), "points"),
        (Fraction(-6, 100), "points"),
    ],
)
def test_points_unit_is_singular_below_two_shown_points(value: Fraction | float, unit: str) -> None:
    assert points_unit(value) == unit


def test_unmeasured_noise_with_a_reason_names_it() -> None:
    source = NoiseSource("j", None, 3, "aucun item exploitable")
    out = text(render(delta_with_noise(Fraction(1, 10), None, None, [source])))
    assert "j : non mesuré (aucun item exploitable)" in out
    assert "requis" not in out


def test_zero_replays_wording() -> None:
    source = NoiseSource("j", None, 0)
    out = text(render(delta_with_noise(Fraction(1, 10), None, None, [source])))
    assert "j : non mesuré (0 rejeu sur 3 requis)" in out


def test_uninterpretable_is_not_styled_as_error() -> None:
    for sources, value in (([OPUS], Fraction(1, 875)), ([RATIONALE_MISSING], Fraction(1, 10))):
        html = render(delta_with_noise(value, None, None, sources))
        assert 'class="delta-conclusion delta-uninterpretable"' in html
        assert "error" not in html.lower()
        assert "alert" not in html.lower()


def test_judge_id_is_escaped() -> None:
    source = NoiseSource("<b>x</b>", None, 0)
    assert "<b>x</b>" not in render(delta_with_noise(Fraction(1), None, None, [source]))


def metric_source(noise_value: float) -> NoiseSource:
    return NoiseSource("m", Noise(noise_value, 3, 10, 6, (), Fraction(0), 0, 0), 3)


@pytest.mark.parametrize(
    ("noise_value", "value", "expected", "unit"),
    [
        (0.01234, 0.0123, "1,24", "point"),  # arrondi vers le haut : 1,23 resterait sous le bruit
        (0.1 + 0.2, 0.29, "30,00", "points"),  # la tolérance évite « 30,01 » pour 0,3000…04
        (0.01991, 0.019, "2,00", "points"),  # 1,99 affiché arrondi vers le haut à 2,00
    ],
)
def test_below_noise_metric_minimal_gap_rounds_up(
    noise_value: float, value: float, expected: str, unit: str
) -> None:
    out = text(render(delta_with_noise(value, None, None, [metric_source(noise_value)])))
    assert "Conclusion : non interprétable — écart inférieur au bruit." in out
    assert f"Il faudrait un écart d'au moins {expected} {unit}." in out
    shown = float(expected.replace(",", ".")) / 100
    assert delta_with_noise(shown, None, None, [metric_source(noise_value)]).status == (
        "above_noise"
    )


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
def test_non_finite_values_are_refused(bad: float) -> None:
    with pytest.raises(ValueError, match="nombre fini"):
        delta_with_noise(bad, None, None, [OPUS])
    with pytest.raises(ValueError, match="borne basse"):
        delta_with_noise(0.1, bad, 0.2, [OPUS])
    with pytest.raises(ValueError, match="bruit de m"):
        delta_with_noise(0.1, None, None, [metric_source(bad)])


def test_format_points_never_negative_zero() -> None:
    assert format_points(-0.0, signed=True) == "+0,00"
    assert format_points(-0.00001, signed=True) == "+0,00"
    assert format_points(-0.00001) == "0,00"

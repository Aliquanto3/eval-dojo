"""Écart et bruit associé (AD-15, AR-N5) : fonction pure, sans web ni base."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

from evaldojo.domain.metrics.noise import MIN_REPLAYS, Noise

# Tolérance de comparaison quand une valeur est un flottant (jamais d'égalité stricte).
FLOAT_TOLERANCE = 1e-9

ABOVE_NOISE = "above_noise"
BELOW_NOISE = "below_noise"
NOISE_UNMEASURED = "noise_unmeasured"


@dataclass(frozen=True)
class NoiseSource:
    """Bruit d'un juge concerné par un écart, avec son nombre de rejeux (≥ 3 requis).

    ``reason`` : pourquoi le bruit manque quand ce n'est pas faute de rejeux (clés
    d'instrument mêlées, aucun item commun exploitable) ; ``None`` sinon.
    """

    judge_id: str
    noise: Noise | None
    n_replays: int
    reason: str | None = None


@dataclass(frozen=True)
class Delta:
    """Un écart, son intervalle éventuel et son bruit.

    ``value``, ``ci_low``, ``ci_high`` et ``noise.value`` sont dans la même unité : une part
    (``Fraction``, ex. 12/875) ou une différence de métrique (``float``) ; « points » = ×100.
    ``noise`` est le plus grand des bruits de ``noise_sources``, ``None`` si l'un manque.
    """

    value: Fraction | float
    ci_low: Fraction | float | None
    ci_high: Fraction | float | None
    noise: Noise | None
    noise_sources: tuple[NoiseSource, ...]

    @property
    def status(self) -> str:
        """``noise_unmeasured``, ``below_noise`` (|value| < bruit) ou ``above_noise``."""
        if self.noise is None:
            return NOISE_UNMEASURED
        magnitude, noise = abs(self.value), self.noise.value
        if isinstance(magnitude, Fraction) and isinstance(noise, Fraction):
            return BELOW_NOISE if magnitude < noise else ABOVE_NOISE
        if float(magnitude) < float(noise) - FLOAT_TOLERANCE:
            return BELOW_NOISE
        return ABOVE_NOISE

    @property
    def noise_verdicts(self) -> int | None:
        """Bruit en verdicts sur ``noise.n_items`` ; ``None`` si le bruit est une métrique."""
        if self.noise is None or not isinstance(self.noise.value, Fraction):
            return None
        return math.ceil(self.noise.value * self.noise.n_items)


def delta_with_noise(
    value: Fraction | float,
    ci_low: Fraction | float | None,
    ci_high: Fraction | float | None,
    noise_sources: Sequence[NoiseSource],
) -> Delta:
    """Seule source de ``Delta.noise`` : le plus grand bruit, ``None`` dès que l'un manque."""
    if not noise_sources:
        raise ValueError("un écart concerne au moins un juge")
    noises = [source.noise for source in noise_sources]
    _require_finite(
        {"valeur": value, "borne basse": ci_low, "borne haute": ci_high}
        | {f"bruit de {s.judge_id}": s.noise.value for s in noise_sources if s.noise is not None}
    )
    noise: Noise | None = None
    if all(item is not None for item in noises):
        noise = max((item for item in noises if item is not None), key=lambda n: float(n.value))
    return Delta(value, ci_low, ci_high, noise, tuple(noise_sources))


def _require_finite(values: dict[str, Fraction | float | None]) -> None:
    """NaN ou infini : erreur explicite plutôt qu'une conclusion inventée (AD-8, AD-15)."""
    for name, item in values.items():
        if isinstance(item, float) and not math.isfinite(item):
            raise ValueError(f"{name} n'est pas un nombre fini : {item!r}")


__all__ = [
    "ABOVE_NOISE",
    "BELOW_NOISE",
    "MIN_REPLAYS",
    "NOISE_UNMEASURED",
    "Delta",
    "NoiseSource",
    "delta_with_noise",
]

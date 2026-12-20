"""Bruit de test-retest d'un juge (AD-15, AR-N1 à AR-N4) : fonction pure."""

from __future__ import annotations

from collections.abc import Callable, Hashable, Mapping
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations

INVALID = "invalid"
MIN_REPLAYS = 3


@dataclass(frozen=True)
class Pass:
    """Un passage : verdicts par ``item_key`` d'une seule clé d'instrument."""

    instrument_key: Hashable
    verdicts: Mapping[str, Hashable]


@dataclass(frozen=True)
class Noise:
    """Bruit de test-retest : maximum, sur les paires de passages, de l'écart entre deux passages.

    ``value`` est une ``Fraction`` exacte (part de verdicts différents) sans ``metric``, un
    ``float`` (|différence du metric|) avec.
    """

    value: Fraction | float
    n_replays: int
    n_items: int
    n_pairs: int
    differing_per_pair: tuple[int, ...]
    mean_differing: Fraction
    unstable_units: int
    n_invalid_excluded: int


class InstrumentKeyMismatchError(ValueError):
    """Les passages ne portent pas tous la même clé d'instrument."""


def test_retest_noise(
    passes: Mapping[int, Pass],
    metric: Callable[[Mapping[str, Hashable]], float] | None = None,
) -> Noise | None:
    """Bruit sur l'original (rang 0) et ses rejeux (rang ≥ 1).

    ``None`` sous 3 rejeux ou sans item commun exploitable à tous les passages (AD-15).
    """
    replays = [index for index in passes if index >= 1]
    if len(replays) < MIN_REPLAYS:
        return None
    if 0 not in passes:
        raise ValueError("le passage original (replay_index = 0) est absent")
    ordered = sorted(passes)
    keys = {passes[index].instrument_key for index in ordered}
    if len(keys) > 1:
        raise InstrumentKeyMismatchError(
            f"clés d'instrument différentes entre passages : {sorted(map(repr, keys))}"
        )

    common = set.intersection(*(set(passes[index].verdicts) for index in ordered))
    invalid_cells = 0
    excluded: set[str] = set()
    for item in common:
        flags = [passes[index].verdicts[item] == INVALID for index in ordered]
        invalid_cells += sum(flags)
        if any(flags):
            excluded.add(item)
    items = sorted(common - excluded)
    if not items:
        # AD-15 : sans item commun exploitable, le bruit n'est pas mesuré (« non interprétable »).
        return None

    columns = {index: [passes[index].verdicts[item] for item in items] for index in ordered}
    pairs = list(combinations(ordered, 2))
    differing = tuple(
        sum(a != b for a, b in zip(columns[left], columns[right], strict=True))
        for left, right in pairs
    )
    unstable = sum(len({columns[index][row] for index in ordered}) > 1 for row in range(len(items)))

    if metric is None:
        value: Fraction | float = Fraction(max(differing), len(items))
    else:
        scores = {index: metric(dict(zip(items, columns[index], strict=True))) for index in ordered}
        value = max(abs(scores[left] - scores[right]) for left, right in pairs)

    return Noise(
        value=value,
        n_replays=len(replays),
        n_items=len(items),
        n_pairs=len(pairs),
        differing_per_pair=differing,
        mean_differing=Fraction(sum(differing), len(pairs)),
        unstable_units=unstable,
        n_invalid_excluded=invalid_cells,
    )


# Le nom est imposé par le contrat (AD-15) : pytest ne doit pas le collecter comme un test.
test_retest_noise.__test__ = False  # type: ignore[attr-defined]

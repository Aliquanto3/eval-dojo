"""Désaccord entre deux juges sur leurs items communs (AD-15) : fonction pure."""

from __future__ import annotations

from collections.abc import Mapping

from evaldojo.domain.metrics.noise import INVALID


def disagreement(a: Mapping[str, str], b: Mapping[str, str]) -> tuple[int, int]:
    """``(items où les deux verdicts diffèrent, items comparés)``.

    Items comparés : ceux que les deux juges ont jugés et dont aucun verdict n'est
    ``invalid`` (même règle que le bruit de test-retest : un échec n'est pas un désaccord).
    """
    common = [item for item in a.keys() & b.keys() if a[item] != INVALID and b[item] != INVALID]
    return sum(a[item] != b[item] for item in common), len(common)

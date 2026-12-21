"""Intervalle de Wilson d'une proportion (AD-14) : fonction pure."""

from __future__ import annotations

import math

# Niveau de confiance de 95 % (quantile 0,975 de la loi normale), celui du socle (AD-14).
Z_95 = 1.959963984540054


def wilson(successes: int, n: int, z: float = Z_95) -> tuple[float, float]:
    """Intervalle de Wilson (sans correction de continuité) de ``successes`` sur ``n``.

    Renvoie ``(borne basse, borne haute)`` en parts (0 à 1), à 95 % par défaut. Sur 12 sur 12,
    la borne basse vaut ≈ 0,758 (valeur de référence d'AD-14). ``n`` doit être positif :
    sans observation il n'y a pas d'intervalle, ``ValueError`` plutôt qu'une valeur inventée.
    """
    if n <= 0:
        raise ValueError(f"n doit être positif : {n!r}")
    if not 0 <= successes <= n:
        raise ValueError(f"successes doit être entre 0 et n : {successes!r} sur {n!r}")
    p = successes / n
    z2 = z * z
    denominator = 1 + z2 / n
    centre = (p + z2 / (2 * n)) / denominator
    half = z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / denominator
    return max(0.0, centre - half), min(1.0, centre + half)

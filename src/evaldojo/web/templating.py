"""Environnement de gabarits Jinja2 (rendu serveur, AD-1)."""

from __future__ import annotations

from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

from evaldojo.domain.metrics.delta import FLOAT_TOLERANCE
from evaldojo.domain.metrics.noise import MIN_REPLAYS

TEMPLATES_DIR = Path(__file__).parent / "templates"


def format_points(value: Fraction | float, signed: bool = False, round_up: bool = False) -> str:
    """Points de pourcentage, 2 décimales, virgule décimale française.

    Arrondi half-up ; ``round_up`` arrondit vers le haut, pour un seuil (« au moins … ») qui
    ne doit jamais s'afficher sous la valeur réelle (un flottant perd d'abord sa tolérance).
    """
    if isinstance(value, Fraction):
        exact = Decimal(value.numerator) / Decimal(value.denominator)
    else:
        exact = Decimal(repr(float(value)))
        if round_up:
            exact -= Decimal(repr(FLOAT_TOLERANCE))
    rounding = ROUND_CEILING if round_up else ROUND_HALF_UP
    points = (exact * 100).quantize(Decimal("0.01"), rounding=rounding)
    if points.is_zero():
        points = abs(points)  # jamais « −0,00 »
    text = f"{points:+f}" if signed else f"{points:f}"
    return text.replace(".", ",").replace("-", "\u2212")


def points_unit(value: Fraction | float, round_up: bool = False) -> str:
    """« point » sous 2 points affichés (singulier français), « points » à partir de 2.

    Décidé sur le nombre tel qu'``format_points`` l'affiche (même arrondi) : « 2,00 points »,
    jamais « 2,00 point » pour une valeur arrondie à 2.
    """
    shown = format_points(value, round_up=round_up).replace(",", ".").replace("\u2212", "-")
    return "point" if abs(Decimal(shown)) < 2 else "points"


def create_template_env() -> Environment:
    env = Environment(
        loader=FileSystemLoader(TEMPLATES_DIR),
        autoescape=select_autoescape(["html"]),
        undefined=StrictUndefined,
    )
    env.filters["points"] = format_points
    env.filters["points_unit"] = points_unit
    env.globals["min_replays"] = MIN_REPLAYS
    return env

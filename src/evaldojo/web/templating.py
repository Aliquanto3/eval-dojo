"""Environnement de gabarits Jinja2 (rendu serveur, AD-1)."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

from evaldojo.domain.metrics.noise import MIN_REPLAYS

TEMPLATES_DIR = Path(__file__).parent / "templates"


def format_points(value: Fraction | float, signed: bool = False) -> str:
    """Points de pourcentage, 2 décimales (arrondi half-up), virgule décimale française."""
    exact = (
        Decimal(value.numerator) / Decimal(value.denominator)
        if isinstance(value, Fraction)
        else Decimal(repr(float(value)))
    )
    points = (exact * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    text = f"{points:+f}" if signed else f"{points:f}"
    return text.replace(".", ",").replace("-", "\u2212")


def create_template_env() -> Environment:
    env = Environment(
        loader=FileSystemLoader(TEMPLATES_DIR),
        autoescape=select_autoescape(["html"]),
        undefined=StrictUndefined,
    )
    env.filters["points"] = format_points
    env.globals["min_replays"] = MIN_REPLAYS
    return env

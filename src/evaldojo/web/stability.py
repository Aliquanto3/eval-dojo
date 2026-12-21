"""Page de stabilité d'une campagne : bruit de chaque juge et comparaison de deux juges
(story 10.4, AD-7, AD-13, AD-15). Aucun appel de LLM : lecture seule de la base."""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction
from typing import Annotated

from fastapi import APIRouter, Query, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import Engine
from sqlalchemy.exc import OperationalError

from evaldojo.adapters.db.engine import create_db_engine
from evaldojo.adapters.db.measure_reader import SqlMeasureReader
from evaldojo.adapters.db.migrations import MIGRATE_HINT
from evaldojo.domain.metrics import (
    Delta,
    InstrumentKeyMismatchError,
    Noise,
    NoiseSource,
    delta_with_noise,
    disagreement,
    test_retest_noise,
    wilson,
)
from evaldojo.domain.metrics.noise import MIN_REPLAYS
from evaldojo.ports.measure_reader import MeasureReader
from evaldojo.settings import Settings
from evaldojo.web.templating import create_template_env, format_points, points_unit


@dataclass(frozen=True)
class JudgeStability:
    judge_id: str
    n_replays: int
    noise: Noise | None
    reason: str | None = None  # bruit absent pour une autre raison que le nombre de rejeux

    @property
    def label(self) -> str:
        """Texte de la ligne (AD-15) : bruit mesuré, ou « non mesuré (n rejeu sur 3 requis) »,
        ou « non mesuré (raison) » quand les rejeux suffisent mais que le bruit manque."""
        if self.noise is None and self.reason:
            return f"non mesuré ({self.reason})"
        if self.noise is None or not isinstance(self.noise.value, Fraction):
            plural = "x" if self.n_replays > 1 else ""
            return f"non mesuré ({self.n_replays} rejeu{plural} sur {MIN_REPLAYS} requis)"
        verdicts = math.ceil(self.noise.value * self.noise.n_items)
        points = format_points(self.noise.value)
        unit = points_unit(self.noise.value)
        return (
            f"{self.n_replays} rejeux — {verdicts} verdicts sur {self.noise.n_items} "
            f"({points} {unit})"
        )


MIXED_KEYS = "clés d'instrument différentes entre passages"


def judge_stability(
    reader: MeasureReader, campaign_id: str, bench_commit: str, judge_id: str
) -> JudgeStability:
    """Bruit d'un juge sous ``bench_commit`` (le commit nommé par la page, AD-7)."""
    try:
        passes = reader.replay_passes(campaign_id, bench_commit, judge_id=judge_id)
    except InstrumentKeyMismatchError:
        # Un même rang porte plusieurs clés : pas de bruit défendable, donc non mesuré.
        return JudgeStability(judge_id, 0, None, MIXED_KEYS)
    n_replays = sum(1 for index in passes if index >= 1)
    try:
        noise = test_retest_noise(passes)
    except InstrumentKeyMismatchError:
        return JudgeStability(judge_id, n_replays, None, MIXED_KEYS)
    reason = None
    if noise is None and n_replays >= MIN_REPLAYS:
        reason = f"{n_replays} rejeux, mais aucun item exploitable commun à tous les passages"
    return JudgeStability(judge_id, n_replays, noise, reason)


@dataclass(frozen=True)
class Comparison:
    a: str
    b: str
    differing: int
    compared: int
    delta: Delta


def compare_judges(
    reader: MeasureReader,
    campaign_id: str,
    bench_commit: str,
    a: JudgeStability,
    b: JudgeStability,
) -> Comparison | None:
    """Écart de désaccord : part des items communs (``replay_index = 0``, AD-7) où les deux
    juges ont un verdict différent. Intervalle : Wilson à 95 % de cette part. ``None`` sans
    item commun comparable."""

    def verdicts(judge_id: str) -> dict[str, str]:
        rows = reader.verdicts_for_metrics(campaign_id, bench_commit, judge_id=judge_id)
        return {v.item_key: v.value for v in rows}

    differing, compared = disagreement(verdicts(a.judge_id), verdicts(b.judge_id))
    if compared == 0:
        return None
    low, high = wilson(differing, compared)
    sources = [NoiseSource(s.judge_id, s.noise, s.n_replays, s.reason) for s in (a, b)]
    delta = delta_with_noise(Fraction(differing, compared), low, high, sources)
    return Comparison(a.judge_id, b.judge_id, differing, compared, delta)


def create_stability_router(settings: Settings) -> APIRouter:
    router = APIRouter()
    env = create_template_env()

    def render(request: Request, status_code: int = 200, **context: object) -> HTMLResponse:
        template = env.get_template("stability.html")
        return HTMLResponse(template.render(**context), status_code=status_code)

    @router.get("/campaigns/{campaign_id}/stability", response_class=HTMLResponse)
    def stability(
        request: Request,
        campaign_id: str,
        a: Annotated[str | None, Query()] = None,
        b: Annotated[str | None, Query()] = None,
    ) -> HTMLResponse:
        if not settings.database_path.is_file():
            # Ne jamais créer une base vide en lisant : seul « evaldojo migrate » la crée (AD-23).
            return render(request, 503, campaign_id=campaign_id, complete=None, error=MIGRATE_HINT)
        engine: Engine = create_db_engine(settings.database_path)
        try:
            return _page(engine, request, campaign_id, a, b)
        except OperationalError:
            # Base non migrée ou remplacée pendant l'exécution : même message qu'au démarrage.
            return render(request, 503, campaign_id=campaign_id, complete=None, error=MIGRATE_HINT)
        finally:
            engine.dispose()

    def _page(
        engine: Engine, request: Request, campaign_id: str, a: str | None, b: str | None
    ) -> HTMLResponse:
        reader = SqlMeasureReader(engine)
        complete = reader.latest_complete_commit(campaign_id)
        if complete is None:
            return render(request, 404, campaign_id=campaign_id, complete=None, error=None)
        judges = [
            judge_stability(reader, campaign_id, complete.bench_commit, judge_id)
            for judge_id in reader.judge_ids(campaign_id, complete.bench_commit)
        ]
        by_id = {judge.judge_id: judge for judge in judges}
        comparison: Comparison | None = None
        message: str | None = None
        if a or b:
            if not a or not b:
                message = "Choisissez deux juges pour les comparer."
            elif a == b:
                message = "Choisissez deux juges différents."
            elif a not in by_id or b not in by_id:
                unknown = a if a not in by_id else b
                message = f"Juge inconnu dans cette campagne : {unknown}."
            else:
                comparison = compare_judges(
                    reader, campaign_id, complete.bench_commit, by_id[a], by_id[b]
                )
                if comparison is None:
                    message = "Ces deux juges n'ont aucun item comparable en commun."
        return render(
            request,
            400 if message and message.startswith("Juge inconnu") else 200,
            campaign_id=campaign_id,
            complete=complete,
            error=None,
            judges=judges,
            measured=any(judge.noise is not None for judge in judges),
            a=a,
            b=b,
            comparison=comparison,
            message=message,
        )

    return router

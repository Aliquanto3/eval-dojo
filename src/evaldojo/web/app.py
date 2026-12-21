"""Application FastAPI : racine de composition côté web (AD-1)."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from evaldojo import __version__
from evaldojo.adapters.db.migrations import schema_status
from evaldojo.adapters.json_logging import close_logging, configure_logging
from evaldojo.settings import Settings
from evaldojo.web.stability import create_stability_router

MIGRATE_HINT = "La base n'est pas à jour : lancez « evaldojo migrate »."


class DatabaseNotReadyError(RuntimeError):
    """La base n'est pas à la tête Alembic."""


def ensure_database_ready(settings: Settings) -> tuple[str, ...]:
    """Renvoie la révision courante, ou lève ``DatabaseNotReadyError`` (AD-23)."""
    status = schema_status(settings.database_path)
    if not status.at_head:
        raise DatabaseNotReadyError(MIGRATE_HINT)
    return status.current


def create_app(settings: Settings) -> FastAPI:
    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        revision = ensure_database_ready(settings)
        logger = configure_logging(settings.logs_dir)
        logger.info(
            "Démarrage d'EvalDojo",
            extra={
                "event": "startup",
                "version": __version__,
                "data_dir": str(settings.data_dir),
                "schema_revision": list(revision),
                # Le registre des modèles (AD-3) viendra avec la passerelle LLM.
                "available_models": [],
            },
        )
        yield
        logger.info("Arrêt d'EvalDojo", extra={"event": "shutdown"})
        close_logging()

    app = FastAPI(title="EvalDojo", version=__version__, lifespan=lifespan)

    @app.get("/health")
    def health() -> JSONResponse:
        status = schema_status(settings.database_path)
        if not status.at_head:
            return JSONResponse({"status": "error", "detail": MIGRATE_HINT}, status_code=503)
        return JSONResponse({"status": "ok", "schema_revision": list(status.current)})

    app.include_router(create_stability_router(settings))

    return app


__all__ = ["DatabaseNotReadyError", "create_app", "ensure_database_ready"]

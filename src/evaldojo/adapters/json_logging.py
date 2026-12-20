"""Journalisation JSON par ligne sous ``EVALDOJO_DATA_DIR/logs`` (conventions de l'architecture).

Aucune clé ni aucun secret : le formateur n'écrit que les champs explicitement passés
dans ``extra`` et masque toute valeur dont le nom évoque un secret.
"""

from __future__ import annotations

import json
import logging
from datetime import UTC, datetime
from pathlib import Path

LOGGER_NAME = "evaldojo"
LOG_FILENAME = "evaldojo.log"
_SECRET_MARKERS = ("key", "secret", "token", "password", "authorization")
_STANDARD_ATTRIBUTES = frozenset(
    logging.LogRecord("", 0, "", 0, "", (), None).__dict__.keys() | {"message", "asctime"}
)


def _is_secret_name(name: str) -> bool:
    lowered = name.lower()
    return any(marker in lowered for marker in _SECRET_MARKERS)


class JsonFormatter(logging.Formatter):
    """Une ligne JSON par enregistrement, horodatée en UTC."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for name, value in record.__dict__.items():
            if name in _STANDARD_ATTRIBUTES or name.startswith("_"):
                continue
            payload[name] = "***" if _is_secret_name(name) else value
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False, default=str)


class _EvalDojoFileHandler(logging.FileHandler):
    """Marqueur : permet de retirer proprement le gestionnaire posé par l'application."""


def configure_logging(logs_dir: Path) -> logging.Logger:
    """Pose (ou remplace) le gestionnaire JSON du journal ``evaldojo`` et le renvoie."""
    logs_dir.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger(LOGGER_NAME)
    close_logging()
    handler = _EvalDojoFileHandler(logs_dir / LOG_FILENAME, encoding="utf-8")
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger


def close_logging() -> None:
    """Ferme le fichier de journal (indispensable avant de supprimer le dossier sous Windows)."""
    logger = logging.getLogger(LOGGER_NAME)
    for handler in list(logger.handlers):
        if isinstance(handler, _EvalDojoFileHandler):
            logger.removeHandler(handler)
            handler.close()

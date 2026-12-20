"""Moteur SQLAlchemy pour la base SQLite locale, en mode WAL (AD-23)."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from sqlalchemy import Engine, create_engine, event


def _set_sqlite_pragmas(dbapi_connection: sqlite3.Connection, _record: object) -> None:
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA foreign_keys=ON")
    finally:
        cursor.close()


def sqlite_url(database_path: Path) -> str:
    return f"sqlite:///{database_path.as_posix()}"


def create_db_engine(database_path: Path) -> Engine:
    """Crée le moteur ; chaque connexion passe en WAL et active les clés étrangères."""
    engine = create_engine(sqlite_url(database_path))
    event.listen(engine, "connect", _set_sqlite_pragmas)
    return engine

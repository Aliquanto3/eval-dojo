"""Sauvegarde de la base par l'API de sauvegarde SQLite (AD-23), jamais par copie de fichier."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path


def _backup_name(database_path: Path, moment: datetime) -> str:
    stamp = moment.astimezone(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    return f"{database_path.stem}-{stamp}{database_path.suffix}"


def backup_database(
    database_path: Path, backups_dir: Path, *, moment: datetime | None = None
) -> Path:
    """Copie la base dans ``backups_dir`` et renvoie le chemin de la copie.

    Lève ``FileNotFoundError`` si la base n'existe pas : on ne crée pas de base vide
    pour la sauvegarder.
    """
    if not database_path.is_file():
        raise FileNotFoundError(database_path)
    backups_dir.mkdir(parents=True, exist_ok=True)
    first = backups_dir / _backup_name(database_path, moment or datetime.now(UTC))
    target = first
    index = 1
    while target.exists():
        target = first.with_name(f"{first.stem}-{index}{first.suffix}")
        index += 1
    with (
        closing(sqlite3.connect(database_path)) as source,
        closing(sqlite3.connect(target)) as destination,
    ):
        source.backup(destination)
    return target

"""Commandes ``evaldojo`` : racine de composition côté ligne de commande (AD-1, AD-23).

Les stories d'import ajoutent leurs sous-commandes à ``import`` via ``_add_import_commands``.
"""

from __future__ import annotations

import argparse
import sqlite3
import sys
from collections.abc import Callable, Sequence

import uvicorn
from sqlalchemy.exc import DatabaseError

from evaldojo import __version__
from evaldojo.adapters.db.backup import backup_database
from evaldojo.adapters.db.migrations import MigrationsNotFoundError, upgrade_to_head
from evaldojo.settings import Settings
from evaldojo.web.app import DatabaseNotReadyError, create_app, ensure_database_ready

Handler = Callable[[argparse.Namespace, Settings], int]


def _print(message: str) -> None:
    print(message)


def _error(message: str) -> None:
    print(message, file=sys.stderr)


def cmd_migrate(_args: argparse.Namespace, settings: Settings) -> int:
    database = settings.database_path
    if database.is_file():
        copy = backup_database(database, settings.backups_dir)
        _print(f"Sauvegarde avant migration : {copy}")
    status = upgrade_to_head(database)
    _print(f"Base à jour ({', '.join(status.current)}) : {database}")
    return 0


def cmd_backup(_args: argparse.Namespace, settings: Settings) -> int:
    try:
        copy = backup_database(settings.database_path, settings.backups_dir)
    except FileNotFoundError:
        _error(f"Aucune base à sauvegarder : {settings.database_path}")
        return 1
    _print(f"Sauvegarde écrite : {copy}")
    return 0


def cmd_serve(_args: argparse.Namespace, settings: Settings) -> int:
    try:
        ensure_database_ready(settings)
    except DatabaseNotReadyError as error:
        _error(str(error))
        return 1
    uvicorn.run(create_app(settings), host=settings.host, port=settings.port, log_config=None)
    return 0


def cmd_import_unavailable(_args: argparse.Namespace, _settings: Settings) -> int:
    _error("Aucun import n'est encore disponible.")
    return 1


def _add_import_commands(subparsers: argparse._SubParsersAction) -> None:
    """Point d'accroche des imports (``import bench`` en 8.3, ``import annotations`` en 8.6)."""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="evaldojo",
        description="EvalDojo : se former à l'évaluation d'IA générative.",
    )
    parser.add_argument("--version", action="version", version=f"evaldojo {__version__}")
    commands = parser.add_subparsers(dest="command", metavar="COMMANDE")

    serve = commands.add_parser("serve", help="démarre l'application web en local")
    serve.set_defaults(handler=cmd_serve)

    migrate = commands.add_parser(
        "migrate", help="crée ou met à jour la base (sauvegarde d'abord une base existante)"
    )
    migrate.set_defaults(handler=cmd_migrate)

    backup = commands.add_parser("backup", help="sauvegarde la base sous backups/")
    backup.set_defaults(handler=cmd_backup)

    import_parser = commands.add_parser("import", help="importe des données dans la base")
    import_parser.set_defaults(handler=cmd_import_unavailable)
    _add_import_commands(import_parser.add_subparsers(dest="import_kind", metavar="SOURCE"))
    return parser


def _use_utf8_when_redirected() -> None:
    """Sortie redirigée (CI, tube) : UTF-8 plutôt que la page de code locale de Windows."""
    for stream in (sys.stdout, sys.stderr):
        if not stream.isatty() and hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def main(argv: Sequence[str] | None = None) -> int:
    _use_utf8_when_redirected()
    parser = build_parser()
    args = parser.parse_args(argv)
    handler: Handler | None = getattr(args, "handler", None)
    if handler is None:
        parser.print_help()
        return 0
    settings = Settings()
    try:
        return handler(args, settings)
    except MigrationsNotFoundError as error:
        _error(str(error))
        return 1
    except sqlite3.DatabaseError, DatabaseError:
        _error(f"Ce fichier n'est pas une base SQLite lisible : {settings.database_path}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

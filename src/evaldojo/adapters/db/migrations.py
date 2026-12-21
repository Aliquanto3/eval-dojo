"""Accès à Alembic : seule voie de migration, appelée par ``evaldojo migrate`` (AD-23).

``upgrade_to_head`` est le seul appel à ``alembic.command`` du projet ; un test le vérifie
par analyse du code source. ``schema_status`` ne fait que lire la révision courante.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from alembic import command
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory

from evaldojo.adapters.db.engine import create_db_engine, sqlite_url

# src/evaldojo/adapters/db/migrations.py -> racine du dépôt : le projet s'exécute depuis
# son clone (``uv sync`` installe le paquet en mode éditable), pas depuis une roue.
MIGRATIONS_DIR = Path(__file__).parents[4] / "migrations"


MIGRATE_HINT = "La base n'est pas à jour : lancez « evaldojo migrate »."


class MigrationsNotFoundError(RuntimeError):
    """Le dossier ``migrations/`` est introuvable (paquet installé hors du dépôt)."""


@dataclass(frozen=True)
class SchemaStatus:
    current: tuple[str, ...]
    heads: tuple[str, ...]

    @property
    def at_head(self) -> bool:
        return bool(self.heads) and set(self.current) == set(self.heads)


def _alembic_config(database_path: Path | None = None) -> Config:
    if not (MIGRATIONS_DIR / "env.py").is_file():
        raise MigrationsNotFoundError(
            f"Migrations introuvables sous {MIGRATIONS_DIR} : lancez EvalDojo depuis son dépôt "
            "cloné (« uv sync » puis « uv run evaldojo »)."
        )
    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS_DIR))
    if database_path is not None:
        config.set_main_option("sqlalchemy.url", sqlite_url(database_path))
    return config


def script_heads() -> tuple[str, ...]:
    """Têtes déclarées par les scripts de ``migrations/`` (une seule attendue)."""
    script = ScriptDirectory.from_config(_alembic_config())
    return tuple(script.get_heads())


def schema_status(database_path: Path) -> SchemaStatus:
    """Révision courante de la base, sans jamais la créer ni la modifier."""
    heads = script_heads()
    if not database_path.is_file():
        return SchemaStatus(current=(), heads=heads)
    engine = create_db_engine(database_path)
    try:
        with engine.connect() as connection:
            current = MigrationContext.configure(connection).get_current_heads()
    finally:
        engine.dispose()
    return SchemaStatus(current=tuple(current), heads=heads)


def upgrade_to_head(database_path: Path) -> SchemaStatus:
    """Monte la base à la tête Alembic (la crée si elle n'existe pas)."""
    database_path.parent.mkdir(parents=True, exist_ok=True)
    config = _alembic_config(database_path)
    engine = create_db_engine(database_path)
    try:
        with engine.begin() as connection:
            config.attributes["connection"] = connection
            command.upgrade(config, "head")
    finally:
        engine.dispose()
    return schema_status(database_path)

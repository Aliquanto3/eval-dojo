"""Environnement Alembic d'EvalDojo.

Ne s'exécute que par ``evaldojo migrate`` : la connexion est fournie par
``evaldojo.adapters.db.migrations.upgrade_to_head`` (AD-23).
"""

from __future__ import annotations

from alembic import context

# Le schéma métier (story 8.2) branchera ici les métadonnées des modèles.
target_metadata = None


def run_migrations_online() -> None:
    connection = context.config.attributes.get("connection")
    if connection is None:
        raise RuntimeError("Les migrations passent par « evaldojo migrate ».")
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        render_as_batch=True,
    )
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    raise RuntimeError("Le mode hors ligne d'Alembic n'est pas pris en charge.")
run_migrations_online()

"""Révision initiale, vide : le schéma de mesure arrive avec la story 8.2.

Revision ID: 0001
Revises:
Create Date: 2026-12-21
"""

from collections.abc import Sequence

revision: str = "0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass

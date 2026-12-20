"""Identifiants et horodatages créés par l'application (conventions du socle).

Toute ligne créée par l'application reçoit un ``uuid.uuid7()`` ; les identifiants importés
sont gardés tels quels (AD-19). Les dates sont en UTC, écrites en ISO 8601.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime


def new_id() -> str:
    """Identifiant d'une ligne créée par l'application : ``uuid.uuid7()`` en texte."""
    return str(uuid.uuid7())


def utc_now() -> datetime:
    return datetime.now(UTC)


def to_utc_iso(moment: datetime) -> str:
    """ISO 8601 en UTC, à largeur fixe (``2026-12-21T08:30:00.000000Z``).

    Refuse une date sans fuseau : la convertir serait deviner son fuseau.
    """
    if moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError(f"date sans fuseau horaire : {moment!r}")
    return moment.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def from_utc_iso(text: str) -> datetime:
    moment = datetime.fromisoformat(text)
    if moment.tzinfo is None:
        raise ValueError(f"date sans fuseau horaire : {text!r}")
    return moment.astimezone(UTC)

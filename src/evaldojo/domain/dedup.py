"""Clé de dédoublonnage des verdicts, étiquettes et annotations (AD-9).

``dedup_key`` est la seule fonction qui la calcule : ``sha256`` (hexadécimal) de
``dataset_id | item_key | juge ou annotateur | coalesce(rubric_version, '∅') |
bench_commit ou pack_id | replay_index``, encodé en UTF-8.

Seul ``item_key`` peut contenir le séparateur ``|`` (les clés du banc commencent par
``<campagne>|``) : les autres champs le refusent, ce qui rend le découpage sans ambiguïté
et la clé injective.
"""

from __future__ import annotations

import hashlib

SEPARATOR = "|"
NULL_MARK = "∅"


def _plain(name: str, value: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{name} doit être une chaîne non vide")
    if SEPARATOR in value:
        raise ValueError(f"{name} ne peut pas contenir « {SEPARATOR} » : {value!r}")
    return value


def dedup_key(
    dataset_id: str,
    item_key: str,
    author: str,
    rubric_version: str | None,
    source: str | None,
    replay_index: int = 0,
) -> str:
    """Clé ``UNIQUE`` d'une ligne de ``verdict``, ``label`` ou ``annotation``.

    ``author`` est le juge (``judge_id``) ou l'annotateur (``author``, ``annotator_id``) ;
    ``source`` est le ``bench_commit`` ou le ``pack_id``, ``None`` pour une annotation
    du tableur. Un ``rubric_version`` ou une ``source`` absents valent ``'∅'``.
    """
    if not isinstance(item_key, str) or not item_key:
        raise ValueError("item_key doit être une chaîne non vide")
    if isinstance(replay_index, bool) or not isinstance(replay_index, int) or replay_index < 0:
        raise ValueError(f"replay_index doit être un entier positif ou nul : {replay_index!r}")
    parts = (
        _plain("dataset_id", dataset_id),
        item_key,
        _plain("author", author),
        NULL_MARK if rubric_version is None else _plain("rubric_version", rubric_version),
        NULL_MARK if source is None else _plain("source", source),
        str(replay_index),
    )
    return hashlib.sha256(SEPARATOR.join(parts).encode("utf-8")).hexdigest()

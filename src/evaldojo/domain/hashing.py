"""Hash canonique d'un objet JSON (AD-5), contrat partagé par l'import et la passerelle LLM.

``sha256_canonical(obj)`` = ``"sha256:" + sha256(json.dumps(obj, sort_keys=True,
ensure_ascii=False, separators=(",", ":")).encode("utf-8"))``. ``canonical_json`` donne
la sérialisation hachée, reprise telle quelle là où un texte JSON est stocké (AD-21).
"""

from __future__ import annotations

import hashlib
import json
from typing import Any

PREFIX = "sha256:"


def canonical_json(obj: Any) -> str:
    """Texte JSON canonique : clés triées, UTF-8 non échappé, sans espace."""
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def sha256_canonical(obj: Any) -> str:
    """``"sha256:"`` suivi du sha256 hexadécimal de ``canonical_json(obj)`` encodé en UTF-8."""
    return PREFIX + hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()

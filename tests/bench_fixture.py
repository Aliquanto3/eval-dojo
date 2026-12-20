"""Données synthétiques du banc au format du contrat d'import (``qb.manifest/1``,
``qb.judgment/1`` et ``/2``), écrites sous ``<racine>/campaigns/<campagne>/``."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

CAMPAIGN = "pilot-20261017"
BENCH_COMMIT = "213ff2b"
MANIFEST_HASH = "a" * 64
SET_HASH = "5" * 64
PROMPT_TEMPLATE_HASH = "7" * 64
CONFIG_HASH = "c" * 64
ENDPOINT = "https://api.anthropic.com/v1/messages/batches"
MODEL = "claude-opus-5-5"
SETTINGS: dict[str, Any] = {"effort": "medium", "max_attempts": 3, "threshold": 0.5}
KEYS = tuple(f"{CAMPAIGN}|q-00{n}|m1|think_off|c{n}|r1" for n in range(1, 4))


def manifest(judge_id: str = "opus", **changes: Any) -> dict[str, Any]:
    document: dict[str, Any] = {
        "schema": "qb.manifest/1",
        "phase": "judgment",
        "campaign": CAMPAIGN,
        "created_at": "2026-10-18T09:30:00Z",
        "blocking": {
            "set": {"id": "pilot-set", "hash": SET_HASH, "n": {"think_off": 10, "think_on": 0}},
            "generation": {"hash": "1" * 64, "resolved": {"models": ["m1"]}},
            "models_resolved": [{"name": "m1"}],
            "ollama_version": "0.13.0",
            "machine": "poste-1",
            "harness_hash": "2" * 64,
            "judge": {
                "id": judge_id,
                "config_hash": CONFIG_HASH,
                "endpoint": ENDPOINT,
                "model": MODEL,
                "settings": copy.deepcopy(SETTINGS),
                "prompt_template_hash": PROMPT_TEMPLATE_HASH,
                "weights_sha256": None,
                "server_version": None,
            },
            "generation_manifest": "3" * 64,
        },
        "informative": {
            "python": "3.14.0",
            "packages": {"anthropic": "1.0.0"},
            "code_commit": "abc1234",
            "nvidia_driver": None,
            "ollama_env": {},
            "checklist": {},
            "prices": None,
        },
    }
    document.update(changes)
    return document


def line_v1(key: str = KEYS[0], judge_id: str = "opus", **changes: Any) -> dict[str, Any]:
    line: dict[str, Any] = {
        "schema": "qb.judgment/1",
        "key": key,
        "generation_key": key.rsplit("|", 1)[0],
        "manifest": MANIFEST_HASH,
        "criterion": "c1",
        "judge": judge_id,
        "verdict": True,
        "probability": None,
        "tokens": {"input": 120, "output": 3},
        "cost_usd": 0.002,
        "attempts": 1,
        "error": None,
        "created_at": "2026-10-18T10:00:00Z",
    }
    line.update(changes)
    return line


def line_v2(key: str = KEYS[0], judge_id: str = "opus-rationale", **changes: Any) -> dict[str, Any]:
    line = line_v1(key, judge_id)
    line.update(
        {
            "schema": "qb.judgment/2",
            "rationale": "La réponse cite la bonne source.",
            "prompt": {"system": "Tu es un juge.", "user": "Critère : c1"},
            "model_version": "claude-opus-5-5-20261001",
        }
    )
    line.update(changes)
    return line


def write_folder(
    root: Path,
    judge_id: str,
    lines: list[dict[str, Any] | str],
    manifest_document: dict[str, Any] | None = None,
    campaign: str = CAMPAIGN,
) -> Path:
    """Écrit ``judgment-<juge>/`` ; une ligne ``str`` est écrite telle quelle."""
    folder = root / "campaigns" / campaign / f"judgment-{judge_id}"
    folder.mkdir(parents=True)
    document = manifest(judge_id) if manifest_document is None else manifest_document
    (folder / "manifest.json").write_text(json.dumps(document), encoding="utf-8")
    text = "".join(
        (line if isinstance(line, str) else json.dumps(line, ensure_ascii=False)) + "\n"
        for line in lines
    )
    (folder / "judgment.jsonl").write_bytes(text.encode("utf-8"))
    return folder


def write_judge(root: Path, judge_id: str, keys: tuple[str, ...] = KEYS) -> Path:
    return write_folder(root, judge_id, [line_v1(key, judge_id) for key in keys])

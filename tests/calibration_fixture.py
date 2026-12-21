"""Fichiers de calibration synthétiques du banc : ``calibration/labels.jsonl`` (``qb.label/1``,
commun à toutes les campagnes) et ``campaigns/<c>/calibration-report.json``."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

from tests.bench_fixture import CAMPAIGN, KEYS


def label_line(
    key: str = KEYS[0], label: Any = True, author: Any = "anael", **changes: Any
) -> dict:
    line: dict[str, Any] = {
        "schema": "qb.label/1",
        "key": key,
        "label": label,
        "author": author,
        "labeled_at": "2026-10-25",
        "note": None,
    }
    line.update(changes)
    return line


def write_labels(root: Path, lines: list[dict[str, Any] | str]) -> Path:
    """Écrit ``<root>/calibration/labels.jsonl`` ; une ligne ``str`` est écrite telle quelle."""
    path = root / "calibration" / "labels.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "".join(
        (line if isinstance(line, str) else json.dumps(line, ensure_ascii=False)) + "\n"
        for line in lines
    )
    path.write_bytes(text.encode("utf-8"))
    return path


def confusion(**changes: Any) -> dict[str, Any]:
    block: dict[str, Any] = {
        "tp": 88,
        "fn": 0,
        "fp": 3,
        "tn": 9,
        "n": 100,
        "tpr": 1.0,
        "tpr_ci_low": 0.958,
        "tpr_ci_high": 1.0,
        "tnr": 0.75,
        "tnr_ci_low": 0.468,
        "tnr_ci_high": 0.911,
        "scott_pi": 0.84,
        "accuracy": 0.97,
    }
    block.update(changes)
    return block


def report(campaign: str = CAMPAIGN) -> dict[str, Any]:
    """Rapport au format du banc, avec des clés de plus que celles que l'import lit."""
    return {
        "campaign": campaign,
        "generation_manifest": "9" * 64,
        "units": {"total": 875},
        "labels": {
            "file_present": True,
            "lines": 100,
            "used": 100,
            "true": 88,
            "false": 12,
            "undecidable": 0,
            "to_label": 0,
            "other_campaigns": 0,
            "authors": 1,
            "multi_annotated": 0,
            "ties": 0,
        },
        "configurations": [
            {"id": "winnow", "kind": "judge", "status": "absent"},
            {"id": "winnow-cascade-haiku", "kind": "cascade", "section": "c", "status": "x"},
            {
                "id": "opus",
                "kind": "judge",
                "status": "present",
                "classes": confusion(),
                "qwen_bias": {
                    "bias": 0.02,
                    "diff_ci": {"low": -0.0698, "high": 0.116},
                    "qwen": {"rate": 0.98},
                },
                "cost": {"total_usd": 1.0},
            },
        ],
        "stratified": None,
        "proposal": {"status": "none_admissible"},
    }


def write_report(root: Path, document: dict[str, Any] | str, campaign: str = CAMPAIGN) -> Path:
    path = root / "campaigns" / campaign / "calibration-report.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    text = document if isinstance(document, str) else json.dumps(document, ensure_ascii=False)
    path.write_bytes(text.encode("utf-8"))
    return path


def without(document: dict[str, Any], *path: str | int) -> dict[str, Any]:
    """Copie de ``document`` sans l'élément désigné par ``path``."""
    copied = copy.deepcopy(document)
    node: Any = copied
    for step in path[:-1]:
        node = node[step]
    del node[path[-1]]
    return copied


def rows(database: Path, sql: str) -> list[tuple]:
    import sqlite3
    from contextlib import closing

    with closing(sqlite3.connect(database)) as connection:
        return connection.execute(sql).fetchall()


def run_import(bench: Path, *extra: str, campaign: str = CAMPAIGN, commit: str = "213ff2b") -> int:
    import evaldojo.cli as cli

    return cli.main(
        ["import", "bench", "--campaign", campaign, "--bench-commit", commit, "--data", str(bench)]
        + list(extra)
    )

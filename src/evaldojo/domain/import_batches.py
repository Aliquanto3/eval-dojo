"""Lots d'import d'une campagne : complétude d'un ``bench_commit`` (AD-7, AD-9).

Un lot du banc est désigné par ``(campaign_id, bench_commit, relative_path)``, le chemin
relatif à la racine des données du banc, en POSIX (``campaigns/<c>/judgment-<juge>``,
``calibration/labels.jsonl``, commun à toutes les campagnes, et
``campaigns/<c>/calibration-report.json``). Une campagne est complète pour un commit quand
chaque dossier de jugement importé, ses étiquettes et son rapport ont un lot ``committed``.
Les dossiers de rejeu sont des dossiers de jugement comme les autres et entrent dans ce
compte (CAP-10, story 10.1).

Date d'import d'un commit (AD-7, « le dernier importé ») : celle de son plus ancien lot
``committed``, soit le premier import du commit. Un ``--replace`` ou une reprise ultérieurs
n'en font pas le dernier importé : seul un commit importé après lui le devient.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime

from evaldojo.domain.measure import ImportBatch

LABELS_PATH = "calibration/labels.jsonl"
CALIBRATION_REPORT_PATH = "calibration-report.json"


def _names(relative_path: str, suffix: str) -> bool:
    return relative_path == suffix or relative_path.endswith(f"/{suffix}")


def is_labels_path(relative_path: str) -> bool:
    return _names(relative_path, LABELS_PATH)


def is_calibration_report_path(relative_path: str) -> bool:
    return _names(relative_path, CALIBRATION_REPORT_PATH)


@dataclass(frozen=True, kw_only=True)
class CompleteCommit:
    """Dernier ``bench_commit`` complet d'une campagne et sa date d'import (UTC) : celle du
    plus ancien lot ``committed`` de ce commit (son premier import)."""

    bench_commit: str
    imported_at: datetime


def complete_commits(batches: Iterable[ImportBatch]) -> list[CompleteCommit]:
    """Commits complets des lots d'une campagne, du plus ancien au plus récent import.

    Un chemin compte s'il a au moins un lot ``committed`` (un lot ``failed`` repris ou
    remplacé ensuite ne bloque pas) ; il faut au moins un dossier de jugement.
    """
    paths: dict[str, dict[str, list[ImportBatch]]] = {}
    for batch in batches:
        if batch.bench_commit is None:
            continue
        paths.setdefault(batch.bench_commit, {}).setdefault(batch.relative_path, []).append(batch)
    found = []
    for commit, by_path in paths.items():
        committed = {
            path: [batch for batch in group if batch.status == "committed"]
            for path, group in by_path.items()
        }
        judgments = [
            path
            for path in committed
            if not is_labels_path(path) and not is_calibration_report_path(path)
        ]
        has_labels = any(is_labels_path(path) and committed[path] for path in committed)
        has_report = any(is_calibration_report_path(path) and committed[path] for path in committed)
        if judgments and has_labels and has_report and all(committed.values()):
            imported_at = min(batch.created_at for group in committed.values() for batch in group)
            found.append(CompleteCommit(bench_commit=commit, imported_at=imported_at))
    return sorted(found, key=lambda complete: (complete.imported_at, complete.bench_commit))


def latest_complete(batches: Iterable[ImportBatch]) -> CompleteCommit | None:
    commits = complete_commits(batches)
    return commits[-1] if commits else None

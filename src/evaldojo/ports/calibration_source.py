"""Port de lecture des fichiers de calibration du banc, appelé par ``app.ingest`` (AD-9).

``calibration/labels.jsonl`` (``qb.label/1``) est commun à toutes les campagnes du banc ;
``campaigns/<campagne>/calibration-report.json`` est propre à la campagne. L'adaptateur les
lit et ne rend que des enregistrements du domaine ; ``app.ingest`` décide des lots.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from evaldojo.domain.measure import Label


@dataclass(frozen=True, kw_only=True)
class LabelLine:
    """Étiquette de la campagne lue à la ligne ``line`` (numérotée depuis 1)."""

    line: int
    label: Label


@dataclass(frozen=True, kw_only=True)
class LabelsRead:
    """Contenu lu de ``labels.jsonl``, ou motif de refus du fichier entier (``failure``).

    ``other_campaign`` et ``to_label`` comptent les lignes ni refusées ni stockées ;
    ``refusals`` porte ``(ligne, motif)`` de chaque ligne refusée à la lecture. ``absent`` : fichier
    introuvable, aucun lot à écrire.
    """

    relative_path: str
    file_sha256: str = ""
    lines: int = 0
    labels: tuple[LabelLine, ...] = ()
    refusals: tuple[tuple[int, str], ...] = ()
    other_campaign: int = 0
    to_label: int = 0
    failure: str | None = None
    absent: bool = False


@dataclass(frozen=True, kw_only=True)
class ReportRead:
    """``calibration-report.json`` : ``report`` est le JSON canonique des seuls champs lus."""

    relative_path: str
    file_sha256: str = ""
    report: str | None = None
    failure: str | None = None
    absent: bool = False


class CalibrationSource(Protocol):
    def read_labels(self, *, import_batch_id: str) -> LabelsRead: ...

    def read_calibration_report(self) -> ReportRead: ...

"""Port de lecture d'un tableur d'annotations (``ed.annotation/1``), appelé par ``app.ingest``.

L'adaptateur lit un CSV UTF-8 ou un XLSX et ne rend que des enregistrements du domaine, ou le
motif de refus du fichier entier (en-têtes, fichier illisible). ``app.ingest`` décide du lot,
des items, des doublons et de la cohérence avec les étiquettes du banc (AD-6, AD-9).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from evaldojo.domain.measure import Annotation

# Colonnes exactes d'``ed.annotation/1``, dans l'ordre du format.
ANNOTATION_COLUMNS: tuple[str, ...] = (
    "item_id",
    "annotator_id",
    "label",
    "critique",
    "rubric_version",
    "annotated_at",
    "blind",
)


@dataclass(frozen=True, kw_only=True)
class AnnotationLine:
    """Annotation lue à la ligne ``line`` du tableur (l'en-tête est la ligne 1)."""

    line: int
    annotation: Annotation


@dataclass(frozen=True, kw_only=True)
class AnnotationsRead:
    """Contenu lu d'un tableur, ou motif de refus du fichier entier (``failure``).

    ``lines`` compte les lignes de données non vides ; ``refusals`` porte ``(ligne, motif)`` de
    chaque ligne refusée à la lecture.
    """

    relative_path: str
    file_sha256: str = ""
    lines: int = 0
    annotations: tuple[AnnotationLine, ...] = ()
    refusals: tuple[tuple[int, str], ...] = ()
    failure: str | None = None


class AnnotationSource(Protocol):
    def read_annotations(self, *, import_batch_id: str) -> AnnotationsRead: ...

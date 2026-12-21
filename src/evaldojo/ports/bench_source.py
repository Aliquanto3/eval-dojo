"""Port de lecture d'une campagne du banc, appelé par ``app.ingest`` (AD-9, AD-21).

L'adaptateur (``adapters.ingest``) lit les fichiers du contrat d'import et applique la
correspondance d'AD-21 ; ``app.ingest`` décide des lots et écrit par ``MeasureWriter``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from evaldojo.domain.measure import InstrumentKey, JudgmentManifest, Verdict


class BenchDataError(RuntimeError):
    """Les données désignées ne sont pas lisibles comme une campagne du banc."""


@dataclass(frozen=True, kw_only=True)
class JudgmentFolderRef:
    """Un dossier ``judgment-<juge>/`` de la campagne, classé par son nom (AD-21).

    ``replay_index`` vaut 0 pour un juge entier, 1 pour ``<id>-replay``, N pour
    ``<id>-replay-N`` ; ``replay_of`` est alors ``<id>``.
    """

    name: str
    relative_path: str
    judge_id: str
    replay_of: str | None = None
    replay_index: int = 0


@dataclass(frozen=True, kw_only=True)
class JudgmentFolderRead:
    """Contenu lu d'un dossier : un lot à écrire, ou un motif de refus du lot entier.

    ``failure`` non nul : le lot est refusé entier et ``verdicts`` est vide. Sinon
    ``verdicts`` porte les lignes acceptées (dans l'ordre du fichier, doublons de
    ``dedup_key`` déjà refusés) et ``refusals`` le motif de chaque ligne refusée.
    """

    relative_path: str
    file_sha256: str
    lines: int = 0
    manifest: JudgmentManifest | None = None
    instrument_key: InstrumentKey | None = None
    verdicts: tuple[Verdict, ...] = ()
    refusals: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    failure: str | None = None


class BenchSource(Protocol):
    def judgment_folders(self) -> list[JudgmentFolderRef]:
        """Dossiers ``judgment-<juge>/`` de la campagne, un juge avant ses rejeux, ceux-ci
        par rang croissant ; lève ``BenchDataError`` si la campagne est introuvable."""
        ...

    def read_judgment_folder(
        self, folder: JudgmentFolderRef, *, import_batch_id: str
    ) -> JudgmentFolderRead: ...


class CommitAncestry(Protocol):
    def ancestry_problem(self, code_commit: str, bench_commit: str) -> str | None:
        """``None`` si ``code_commit`` est un ancêtre de ``bench_commit``, sinon le motif
        de l'avertissement (non ancêtre, commit inconnu, git introuvable)."""
        ...

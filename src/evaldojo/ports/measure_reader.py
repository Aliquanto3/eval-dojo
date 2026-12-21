"""Port de lecture des lots d'import et des commits complets d'une campagne (AD-7, AD-9).

Lecture seule : ``app.ingest`` s'en sert pour décider du réimport d'un fichier et du
rangement d'un rejeu, les calculs pour choisir le commit d'une campagne
(``latest_complete_commit``) et lire ses verdicts : ``verdicts_for_metrics`` pour tout
calcul ponctuel, série ou comparaison, ``replay_passes`` pour le seul bruit de test-retest.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Protocol

from evaldojo.domain.import_batches import CompleteCommit
from evaldojo.domain.measure import ImportBatch, InstrumentKey, Verdict
from evaldojo.domain.metrics.noise import Pass


class MeasureReader(Protocol):
    def import_batch(self, batch_id: str) -> ImportBatch | None:
        """Le lot ``batch_id``, ou ``None`` s'il n'existe pas."""
        ...

    def committed_batch(
        self, campaign_id: str, bench_commit: str, relative_path: str
    ) -> ImportBatch | None:
        """Le dernier lot ``committed`` de ce fichier sous ce commit, ou ``None``."""
        ...

    def committed_batches(
        self, campaign_id: str, bench_commit: str, relative_path: str
    ) -> list[ImportBatch]:
        """Les lots ``committed`` de ce fichier sous ce commit, du plus ancien au plus récent
        (plusieurs pour ``labels.jsonl`` relu après l'arrivée d'items, story 8.4)."""
        ...

    def committed_annotation_batches(
        self, dataset_id: str, relative_path: str
    ) -> list[ImportBatch]:
        """Les lots ``committed`` de ``kind = annotation`` de ce fichier pour ce ``dataset``,
        du plus ancien au plus récent (story 8.6)."""
        ...

    def latest_complete_commit(self, campaign_id: str) -> CompleteCommit | None:
        """Le dernier commit importé où la campagne est complète, avec sa date d'import ;
        ``None`` si aucun ne l'est."""
        ...

    def judge_ids(self, campaign_id: str, bench_commit: str | None = None) -> list[str]:
        """Juges ayant des verdicts sous ce commit (par défaut le dernier commit complet),
        par ordre alphabétique ; vide sans commit complet. Les rejeux sont rangés sous leur
        juge de base (AD-21) : ils n'ajoutent aucun nom."""
        ...

    def original_instrument_key(
        self, campaign_id: str, bench_commit: str, judge_id: str
    ) -> InstrumentKey | None:
        """Clé d'instrument des verdicts ``replay_index = 0`` de ``judge_id`` importés sous ce
        commit ; ``None`` si l'original n'y est pas importé (ou porte plusieurs clés)."""
        ...

    def verdicts_for_metrics(
        self, campaign_id: str, bench_commit: str | None = None, *, judge_id: str
    ) -> list[Verdict]:
        """Verdicts d'un juge pour les calculs : ``replay_index = 0`` seulement (AD-7).

        Tout calcul ponctuel, toute série et toute comparaison lisent les verdicts par cette
        fonction, jamais la table : les rejeux n'y entrent pas. ``bench_commit`` vaut par
        défaut le dernier commit complet de la campagne (liste vide s'il n'y en a aucun).
        """
        ...

    def replay_passes(
        self, campaign_id: str, bench_commit: str | None = None, *, judge_id: str
    ) -> Mapping[int, Pass]:
        """Passages d'un juge par ``replay_index`` (0, l'original, compris), pour
        ``domain.metrics.test_retest_noise`` seul (AD-15). Même commit par défaut que
        ``verdicts_for_metrics`` ; vide sans commit complet."""
        ...

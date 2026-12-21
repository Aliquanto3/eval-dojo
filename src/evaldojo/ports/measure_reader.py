"""Port de lecture des lots d'import et des commits complets d'une campagne (AD-7, AD-9).

Lecture seule : ``app.ingest`` s'en sert pour décider du réimport d'un fichier, les
calculs pour choisir le commit d'une campagne (``latest_complete_commit``).
"""

from __future__ import annotations

from typing import Protocol

from evaldojo.domain.import_batches import CompleteCommit
from evaldojo.domain.measure import ImportBatch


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

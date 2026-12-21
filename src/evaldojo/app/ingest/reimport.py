"""Réimport d'un fichier du banc : ignorer, refuser, remplacer, reprendre (AD-9, FR8.5).

Valable pour tout lot désigné par ``(campaign_id, bench_commit, relative_path)`` ou, pour un
tableur d'annotations, par ``(dataset_id, relative_path)`` (``decide_annotations``) :

- un lot ``committed`` de même ``sha256`` existe : le fichier est ignoré, rien n'est écrit ;
- un lot ``committed`` d'un autre ``sha256`` existe : le fichier est refusé, rien n'est
  écrit (pas de lot ``failed`` : le contenu n'est pas en cause) ; avec ``--replace``, les
  lignes de l'ancien lot et l'ancien lot sont supprimés dans la transaction qui écrit le
  nouveau, qui garde la trace du remplacement dans ses avertissements ; si le chemin a
  plusieurs lots ``committed`` (relectures incrémentales des étiquettes), tous le sont ;
- sinon le fichier est importé.

``--retry`` d'un lot ``failed`` crée un nouveau lot pour le même chemin et garde le lot
``failed`` tel quel, en historique : le nouveau lot porte « reprise du lot <id> ».
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Literal

from evaldojo.domain.measure import ImportBatch
from evaldojo.ports.measure_reader import MeasureReader
from evaldojo.ports.measure_store import MeasureSession, MeasureWriter

ALREADY_IMPORTED = "déjà importé sous ce bench_commit, même sha256"
MODIFIED_DATA = "données modifiées sous le même bench_commit"

Action = Literal["import", "ignore", "refuse"]


ANNOTATIONS_ALREADY_IMPORTED = "déjà importé pour ce dataset, même sha256"
ANNOTATIONS_MODIFIED_DATA = "fichier modifié sous le même dataset et le même nom"


def modified_data_reason(previous: ImportBatch, label: str = MODIFIED_DATA) -> str:
    return f"{label} (lot {previous.id}) : relancez avec --replace pour le remplacer"


def replaced_warning(previous: ImportBatch) -> str:
    return (
        f"remplace le lot {previous.id} (sha256 {previous.file_sha256}, "
        f"{previous.accepted} ligne(s) acceptée(s) supprimée(s))"
    )


def retry_warning(batch_id: str) -> str:
    return f"reprise du lot {batch_id}"


@dataclass(frozen=True, kw_only=True)
class Decision:
    """Ce que l'import fait d'un fichier ; ``replaces`` : le dernier lot que ``--replace``
    supprime, ``replaces_older`` : les lots ``committed`` plus anciens du même chemin, supprimés
    avec lui (relectures incrémentales des étiquettes, story 8.4)."""

    action: Action
    reason: str = ""
    replaces: ImportBatch | None = None
    replaces_older: tuple[ImportBatch, ...] = ()

    def replaced(self) -> tuple[ImportBatch, ...]:
        """Tous les lots supprimés par ``--replace``, du plus ancien au plus récent."""
        return () if self.replaces is None else (*self.replaces_older, self.replaces)

    def warnings(self) -> tuple[str, ...]:
        return tuple(replaced_warning(batch) for batch in self.replaced())


def decide(
    reader: MeasureReader,
    *,
    campaign_id: str,
    bench_commit: str,
    relative_path: str,
    file_sha256: str,
    replace: bool = False,
) -> Decision:
    batches = reader.committed_batches(campaign_id, bench_commit, relative_path)
    return decide_among(batches, file_sha256=file_sha256, replace=replace)


def decide_annotations(
    reader: MeasureReader,
    *,
    dataset_id: str,
    relative_path: str,
    file_sha256: str,
    replace: bool = False,
) -> Decision:
    """Même règle pour un tableur d'annotations, désigné par ``(dataset_id, relative_path)``
    (ni campagne ni ``bench_commit``, story 8.6)."""
    batches = reader.committed_annotation_batches(dataset_id, relative_path)
    return decide_among(
        batches,
        file_sha256=file_sha256,
        replace=replace,
        already=ANNOTATIONS_ALREADY_IMPORTED,
        modified=ANNOTATIONS_MODIFIED_DATA,
    )


def decide_among(
    batches: list[ImportBatch],
    *,
    file_sha256: str,
    replace: bool,
    already: str = ALREADY_IMPORTED,
    modified: str = MODIFIED_DATA,
) -> Decision:
    """Décision sur les lots ``committed`` (du plus ancien au plus récent) du même fichier."""
    if not batches:
        return Decision(action="import")
    *older, previous = batches
    if previous.file_sha256 == file_sha256:
        return Decision(action="ignore", reason=already)
    if not replace:
        return Decision(action="refuse", reason=modified_data_reason(previous, modified))
    return Decision(action="import", replaces=previous, replaces_older=tuple(older))


@contextmanager
def batch_transaction(
    session: MeasureSession, batch: ImportBatch, decision: Decision
) -> Iterator[MeasureWriter]:
    """Transaction d'un lot : écrit ``batch``, supprime les anciens lots remplacés s'il y en
    a, puis rend la main pour les lignes. Toute erreur annule tout : les anciens lots restent."""
    with session.transaction() as writer:
        writer.add_import_batch(batch)
        for replaced in decision.replaced():
            writer.delete_batch(replaced.id, successor_id=batch.id)
        yield writer


class RetryError(RuntimeError):
    """Le lot demandé à ``--retry`` n'existe pas ou ne peut pas être repris."""


def batch_to_retry(reader: MeasureReader, batch_id: str) -> ImportBatch:
    batch = reader.import_batch(batch_id)
    if batch is None:
        raise RetryError(f"Lot introuvable : {batch_id}")
    if batch.status != "failed":
        raise RetryError(f"Le lot {batch_id} est {batch.status} : seul un lot failed se reprend.")
    if batch.kind != "bench" or batch.campaign_id is None or batch.bench_commit is None:
        raise RetryError(f"Le lot {batch_id} n'est pas un lot du banc : reprise non gérée.")
    return batch

"""Enregistrements des données de mesure, tels qu'``app.ingest`` les remet au dépôt (AD-6).

Un champ par colonne de la table du même nom. Un champ que la source ne fournit pas vaut
``None`` (AD-8). Les textes JSON (``raw_value``, ``prompt_text``, ``settings``,
``report``) sont déjà sérialisés par l'analyseur qui les lit. ``dedup_key`` n'est pas un
champ : il est calculé par ``domain.dedup.dedup_key`` (AD-9).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal, NamedTuple

from evaldojo.domain.dedup import dedup_key
from evaldojo.domain.ids import new_id, utc_now

DatasetKind = Literal["bench", "pack", "content"]
Origin = Literal["bench_import", "public_pack", "learner_run"]
Role = Literal["A", "B", "C"]
JudgmentType = Literal["binary", "pairwise", "ordinal"]
HumanValue = Literal["true", "false", "undecidable"]
BatchKind = Literal["bench", "annotation", "pack"]
BatchStatus = Literal["committed", "failed"]

DATASET_KINDS: tuple[str, ...] = ("bench", "pack", "content")
ORIGINS: tuple[str, ...] = ("bench_import", "public_pack", "learner_run")
ROLES: tuple[str, ...] = ("A", "B", "C")
JUDGMENT_TYPES: tuple[str, ...] = ("binary", "pairwise", "ordinal")
BINARY_VALUES: tuple[str, ...] = ("true", "false", "undecidable", "invalid")
PAIRWISE_VALUES: tuple[str, ...] = ("A", "B", "tie", "invalid")
HUMAN_VALUES: tuple[str, ...] = ("true", "false", "undecidable")
BATCH_KINDS: tuple[str, ...] = ("bench", "annotation", "pack")
BATCH_STATUSES: tuple[str, ...] = ("committed", "failed")


class InstrumentKey(NamedTuple):
    """Clé d'instrument d'un verdict (AD-7) : une série ne regroupe que des verdicts de même
    clé, et un rejeu n'est rangé sous son juge de base qu'à clé égale (AD-21)."""

    model_id: str | None
    instrument_prompt_hash: str | None
    rubric_version: str | None


@dataclass(frozen=True, kw_only=True)
class Dataset:
    id: str
    kind: DatasetKind
    license: str | None = None
    attribution: str | None = None
    created_at: datetime = field(default_factory=utc_now)


@dataclass(frozen=True, kw_only=True)
class Item:
    dataset_id: str
    item_key: str
    import_batch_id: str | None = None
    created_at: datetime = field(default_factory=utc_now)


@dataclass(frozen=True, kw_only=True)
class Annotator:
    """Un pseudonyme, commun à ``label.author`` et ``annotation.annotator_id`` (AD-6)."""

    id: str
    created_at: datetime = field(default_factory=utc_now)


@dataclass(frozen=True, kw_only=True)
class ImportBatch:
    """Un fichier (ou un dossier ``judgment-<juge>/`` du banc) importé en une transaction."""

    kind: BatchKind
    relative_path: str
    file_sha256: str
    status: BatchStatus
    campaign_id: str | None = None
    bench_commit: str | None = None
    dataset_id: str | None = None
    accepted: int = 0
    refused: int = 0
    reasons: tuple[str, ...] = ()
    warnings: tuple[str, ...] = ()
    id: str = field(default_factory=new_id)
    created_at: datetime = field(default_factory=utc_now)


@dataclass(frozen=True, kw_only=True)
class JudgmentManifest:
    """Manifeste de jugement du banc (AD-9) ; hashes opaques, ``created_at`` du banc."""

    campaign_id: str
    bench_commit: str
    judge_id: str
    manifest_hash: str
    import_batch_id: str
    config_hash: str | None = None
    prompt_template_hash: str | None = None
    model: str | None = None
    endpoint: str | None = None
    settings: str | None = None
    weights_sha256: str | None = None
    server_version: str | None = None
    set_id: str | None = None
    set_hash: str | None = None
    code_commit: str | None = None
    created_at: datetime | None = None
    id: str = field(default_factory=new_id)


@dataclass(frozen=True, kw_only=True)
class Verdict:
    """Un verdict, colonnes d'AD-21."""

    dataset_id: str
    item_key: str
    origin: Origin
    role: Role
    judge_id: str
    judgment_type: JudgmentType
    value: str
    model_id: str | None = None
    model_version: str | None = None
    provider: str | None = None
    judged_at: datetime | None = None
    instrument_prompt_hash: str | None = None
    rubric_version: str | None = None
    prompt_text: str | None = None
    output_text: str | None = None
    rationale: str | None = None
    raw_value: str | None = None
    error: str | None = None
    generator_family: str | None = None
    campaign_id: str | None = None
    bench_commit: str | None = None
    pack_id: str | None = None
    judgment_manifest_id: str | None = None
    replay_group: str | None = None
    replay_index: int = 0
    run_id: str | None = None
    llm_call_id: str | None = None
    import_batch_id: str | None = None
    id: str = field(default_factory=new_id)

    @property
    def dedup_key(self) -> str:
        return dedup_key(
            self.dataset_id,
            self.item_key,
            self.judge_id,
            self.rubric_version,
            self.bench_commit or self.pack_id,
            self.replay_index,
        )

    @property
    def instrument_key(self) -> InstrumentKey:
        return InstrumentKey(self.model_id, self.instrument_prompt_hash, self.rubric_version)


@dataclass(frozen=True, kw_only=True)
class Label:
    """Étiquette du banc (``qb.label/1``) : une ligne par item et par ``author``."""

    dataset_id: str
    item_key: str
    author: str
    value: HumanValue
    bench_commit: str
    import_batch_id: str
    labeled_at: datetime | None = None
    note: str | None = None
    id: str = field(default_factory=new_id)

    @property
    def dedup_key(self) -> str:
        return dedup_key(self.dataset_id, self.item_key, self.author, None, self.bench_commit)


@dataclass(frozen=True, kw_only=True)
class Annotation:
    """Annotation du tableur (``ed.annotation/1``) ou de l'écran d'annotation."""

    dataset_id: str
    item_key: str
    annotator_id: str
    value: HumanValue
    critique: str | None = None
    rubric_version: str | None = None
    annotated_at: datetime | None = None
    blind: bool | None = None
    import_batch_id: str | None = None
    id: str = field(default_factory=new_id)

    @property
    def dedup_key(self) -> str:
        return dedup_key(
            self.dataset_id, self.item_key, self.annotator_id, self.rubric_version, None
        )


@dataclass(frozen=True, kw_only=True)
class CalibrationReport:
    """Rapport de calibration du banc, rattaché à ``(campaign_id, bench_commit)`` (AD-20)."""

    campaign_id: str
    bench_commit: str
    import_batch_id: str
    report: str
    id: str = field(default_factory=new_id)
    created_at: datetime = field(default_factory=utc_now)

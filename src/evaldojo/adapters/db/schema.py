"""Tables des données de mesure (AD-6, AD-9, AD-19, AD-21).

Le schéma en base est créé par les migrations Alembic seules (AD-23) ; ces métadonnées
servent au dépôt et à ``migrations/env.py``. Un test compare les deux.
Aucune contrainte d'unicité ne porte sur une colonne NULLable (AD-9).
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Dialect,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    MetaData,
    Table,
    Text,
    TypeDecorator,
    text,
)

from evaldojo.domain.ids import from_utc_iso, to_utc_iso
from evaldojo.domain.measure import (
    BATCH_KINDS,
    BATCH_STATUSES,
    BINARY_VALUES,
    DATASET_KINDS,
    HUMAN_VALUES,
    JUDGMENT_TYPES,
    ORIGINS,
    PAIRWISE_VALUES,
    ROLES,
)

NAMING_CONVENTION = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_N_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

metadata = MetaData(naming_convention=NAMING_CONVENTION)


class UtcDateTime(TypeDecorator[datetime]):
    """Date stockée en texte ISO 8601 UTC ; une date sans fuseau est refusée."""

    impl = Text
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: Dialect) -> str | None:
        return None if value is None else to_utc_iso(value)

    def process_result_value(self, value: str | None, dialect: Dialect) -> datetime | None:
        return None if value is None else from_utc_iso(value)


def _in(column: str, values: tuple[str, ...]) -> str:
    quoted = ", ".join(f"'{value}'" for value in values)
    return f"{column} IN ({quoted})"


dataset = Table(
    "dataset",
    metadata,
    Column("id", Text, primary_key=True),
    Column("kind", Text, nullable=False),
    Column("license", Text),
    Column("attribution", Text),
    Column("created_at", UtcDateTime, nullable=False),
    CheckConstraint(_in("kind", DATASET_KINDS), name="kind"),
)

import_batch = Table(
    "import_batch",
    metadata,
    Column("id", Text, primary_key=True),
    Column("kind", Text, nullable=False),
    Column("relative_path", Text, nullable=False),
    Column("file_sha256", Text, nullable=False),
    Column("campaign_id", Text),
    Column("bench_commit", Text),
    Column("dataset_id", Text),
    Column("accepted", Integer, nullable=False, server_default=text("0")),
    Column("refused", Integer, nullable=False, server_default=text("0")),
    Column("reasons", Text, nullable=False, server_default=text("'[]'")),
    Column("warnings", Text, nullable=False, server_default=text("'[]'")),
    Column("status", Text, nullable=False),
    Column("created_at", UtcDateTime, nullable=False),
    CheckConstraint(_in("kind", BATCH_KINDS), name="kind"),
    CheckConstraint(_in("status", BATCH_STATUSES), name="status"),
    CheckConstraint("accepted >= 0 AND refused >= 0", name="counts"),
    Index(None, "campaign_id", "bench_commit", "relative_path"),
)

item = Table(
    "item",
    metadata,
    Column("dataset_id", Text, ForeignKey("dataset.id"), primary_key=True),
    Column("item_key", Text, primary_key=True),
    Column("import_batch_id", Text, ForeignKey("import_batch.id")),
    Column("created_at", UtcDateTime, nullable=False),
)

annotator = Table(
    "annotator",
    metadata,
    Column("id", Text, primary_key=True),
    Column("created_at", UtcDateTime, nullable=False),
)

judgment_manifest = Table(
    "judgment_manifest",
    metadata,
    Column("id", Text, primary_key=True),
    Column("campaign_id", Text, nullable=False),
    Column("bench_commit", Text, nullable=False),
    Column("judge_id", Text, nullable=False),
    Column("manifest_hash", Text, nullable=False),
    Column("config_hash", Text),
    Column("prompt_template_hash", Text),
    Column("model", Text),
    Column("endpoint", Text),
    Column("settings", Text),
    Column("weights_sha256", Text),
    Column("server_version", Text),
    Column("set_id", Text),
    Column("set_hash", Text),
    Column("code_commit", Text),
    Column("created_at", UtcDateTime),
    Column("import_batch_id", Text, ForeignKey("import_batch.id"), nullable=False),
)

_ITEM_FK = ("dataset_id", "item_key")
_ITEM_REF = ("item.dataset_id", "item.item_key")

verdict = Table(
    "verdict",
    metadata,
    Column("id", Text, primary_key=True),
    Column("dataset_id", Text, nullable=False),
    Column("item_key", Text, nullable=False),
    Column("origin", Text, nullable=False),
    Column("role", Text, nullable=False),
    Column("judge_id", Text, nullable=False),
    Column("model_id", Text),
    Column("model_version", Text),
    Column("provider", Text),
    Column("judged_at", UtcDateTime),
    Column("instrument_prompt_hash", Text),
    Column("rubric_version", Text),
    Column("prompt_text", Text),
    Column("output_text", Text),
    Column("rationale", Text),
    Column("judgment_type", Text, nullable=False),
    Column("value", Text, nullable=False),
    Column("raw_value", Text),
    Column("error", Text),
    Column("generator_family", Text),
    Column("campaign_id", Text),
    Column("bench_commit", Text),
    Column("pack_id", Text),
    Column("judgment_manifest_id", Text, ForeignKey("judgment_manifest.id")),
    Column("replay_group", Text),
    Column("replay_index", Integer, nullable=False, server_default=text("0")),
    Column("run_id", Text),
    Column("llm_call_id", Text),
    Column("import_batch_id", Text, ForeignKey("import_batch.id")),
    Column("dedup_key", Text, nullable=False, unique=True),
    ForeignKeyConstraint(_ITEM_FK, _ITEM_REF),
    CheckConstraint(_in("origin", ORIGINS), name="origin"),
    CheckConstraint(_in("role", ROLES), name="role"),
    CheckConstraint(_in("judgment_type", JUDGMENT_TYPES), name="judgment_type"),
    CheckConstraint(
        "(judgment_type = 'binary' AND "
        + _in("value", BINARY_VALUES)
        + ") OR (judgment_type = 'pairwise' AND "
        + _in("value", PAIRWISE_VALUES)
        + ") OR (judgment_type = 'ordinal' AND (value = 'invalid'"
        " OR CAST(CAST(value AS INTEGER) AS TEXT) = value))",
        name="value",
    ),
    CheckConstraint("replay_index >= 0", name="replay_index"),
    Index(None, "dataset_id", "item_key"),
)

label = Table(
    "label",
    metadata,
    Column("id", Text, primary_key=True),
    Column("dataset_id", Text, nullable=False),
    Column("item_key", Text, nullable=False),
    Column("author", Text, ForeignKey("annotator.id"), nullable=False),
    Column("value", Text, nullable=False),
    Column("labeled_at", UtcDateTime),
    Column("note", Text),
    Column("bench_commit", Text, nullable=False),
    Column("import_batch_id", Text, ForeignKey("import_batch.id"), nullable=False),
    Column("dedup_key", Text, nullable=False, unique=True),
    ForeignKeyConstraint(_ITEM_FK, _ITEM_REF),
    CheckConstraint(_in("value", HUMAN_VALUES), name="value"),
    Index(None, "dataset_id", "item_key"),
)

annotation = Table(
    "annotation",
    metadata,
    Column("id", Text, primary_key=True),
    Column("dataset_id", Text, nullable=False),
    Column("item_key", Text, nullable=False),
    Column("annotator_id", Text, ForeignKey("annotator.id"), nullable=False),
    Column("value", Text, nullable=False),
    Column("critique", Text),
    Column("rubric_version", Text),
    Column("annotated_at", UtcDateTime),
    Column("blind", Boolean),
    Column("import_batch_id", Text, ForeignKey("import_batch.id")),
    Column("dedup_key", Text, nullable=False, unique=True),
    ForeignKeyConstraint(_ITEM_FK, _ITEM_REF),
    CheckConstraint(_in("value", HUMAN_VALUES), name="value"),
    Index(None, "dataset_id", "item_key"),
)

calibration_report = Table(
    "calibration_report",
    metadata,
    Column("id", Text, primary_key=True),
    Column("campaign_id", Text, nullable=False),
    Column("bench_commit", Text, nullable=False),
    Column("report", Text, nullable=False),
    Column("import_batch_id", Text, ForeignKey("import_batch.id"), nullable=False),
    Column("created_at", UtcDateTime, nullable=False),
)

MEASURE_TABLES: tuple[str, ...] = (
    "dataset",
    "item",
    "verdict",
    "judgment_manifest",
    "label",
    "annotation",
    "annotator",
    "calibration_report",
    "import_batch",
)

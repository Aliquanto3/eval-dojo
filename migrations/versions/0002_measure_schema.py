"""Schéma des données de mesure (story 8.2 ; AD-6, AD-9, AD-19, AD-21).

Neuf tables : ``dataset``, ``import_batch``, ``item``, ``annotator``,
``judgment_manifest``, ``verdict``, ``label``, ``annotation``, ``calibration_report``.
Les valeurs admises sont recopiées ici en dur : une migration ne suit pas le code.

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-21
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | Sequence[str] | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

HUMAN_VALUES = "value IN ('true', 'false', 'undecidable')"


def _pk(table: str, *columns: str) -> sa.PrimaryKeyConstraint:
    return sa.PrimaryKeyConstraint(*columns, name=f"pk_{table}")


def _fk(table: str, column: str, target: str) -> sa.ForeignKeyConstraint:
    return sa.ForeignKeyConstraint([column], [f"{target}.id"], name=f"fk_{table}_{column}_{target}")


def _item_fk(table: str) -> sa.ForeignKeyConstraint:
    return sa.ForeignKeyConstraint(
        ["dataset_id", "item_key"],
        ["item.dataset_id", "item.item_key"],
        name=f"fk_{table}_dataset_id_item_key_item",
    )


def upgrade() -> None:
    op.create_table(
        "dataset",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("license", sa.Text(), nullable=True),
        sa.Column("attribution", sa.Text(), nullable=True),
        sa.Column("created_at", sa.Text(), nullable=False),
        sa.CheckConstraint("kind IN ('bench', 'pack', 'content')", name=op.f("ck_dataset_kind")),
        _pk("dataset", "id"),
    )
    op.create_table(
        "import_batch",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("relative_path", sa.Text(), nullable=False),
        sa.Column("file_sha256", sa.Text(), nullable=False),
        sa.Column("campaign_id", sa.Text(), nullable=True),
        sa.Column("bench_commit", sa.Text(), nullable=True),
        sa.Column("dataset_id", sa.Text(), nullable=True),
        sa.Column("accepted", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("refused", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("reasons", sa.Text(), server_default=sa.text("'[]'"), nullable=False),
        sa.Column("warnings", sa.Text(), server_default=sa.text("'[]'"), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("created_at", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "kind IN ('bench', 'annotation', 'pack')", name=op.f("ck_import_batch_kind")
        ),
        sa.CheckConstraint(
            "status IN ('committed', 'failed')", name=op.f("ck_import_batch_status")
        ),
        sa.CheckConstraint("accepted >= 0 AND refused >= 0", name=op.f("ck_import_batch_counts")),
        _pk("import_batch", "id"),
    )
    op.create_index(
        "ix_import_batch_campaign_id_bench_commit_relative_path",
        "import_batch",
        ["campaign_id", "bench_commit", "relative_path"],
    )
    op.create_table(
        "item",
        sa.Column("dataset_id", sa.Text(), nullable=False),
        sa.Column("item_key", sa.Text(), nullable=False),
        sa.Column("import_batch_id", sa.Text(), nullable=True),
        sa.Column("created_at", sa.Text(), nullable=False),
        _fk("item", "dataset_id", "dataset"),
        _fk("item", "import_batch_id", "import_batch"),
        _pk("item", "dataset_id", "item_key"),
    )
    op.create_table(
        "annotator",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("created_at", sa.Text(), nullable=False),
        _pk("annotator", "id"),
    )
    op.create_table(
        "judgment_manifest",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("campaign_id", sa.Text(), nullable=False),
        sa.Column("bench_commit", sa.Text(), nullable=False),
        sa.Column("judge_id", sa.Text(), nullable=False),
        sa.Column("manifest_hash", sa.Text(), nullable=False),
        sa.Column("config_hash", sa.Text(), nullable=True),
        sa.Column("prompt_template_hash", sa.Text(), nullable=True),
        sa.Column("model", sa.Text(), nullable=True),
        sa.Column("endpoint", sa.Text(), nullable=True),
        sa.Column("settings", sa.Text(), nullable=True),
        sa.Column("weights_sha256", sa.Text(), nullable=True),
        sa.Column("server_version", sa.Text(), nullable=True),
        sa.Column("set_id", sa.Text(), nullable=True),
        sa.Column("set_hash", sa.Text(), nullable=True),
        sa.Column("code_commit", sa.Text(), nullable=True),
        sa.Column("created_at", sa.Text(), nullable=True),
        sa.Column("import_batch_id", sa.Text(), nullable=False),
        _fk("judgment_manifest", "import_batch_id", "import_batch"),
        _pk("judgment_manifest", "id"),
    )
    op.create_table(
        "verdict",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("dataset_id", sa.Text(), nullable=False),
        sa.Column("item_key", sa.Text(), nullable=False),
        sa.Column("origin", sa.Text(), nullable=False),
        sa.Column("role", sa.Text(), nullable=False),
        sa.Column("judge_id", sa.Text(), nullable=False),
        sa.Column("model_id", sa.Text(), nullable=True),
        sa.Column("model_version", sa.Text(), nullable=True),
        sa.Column("provider", sa.Text(), nullable=True),
        sa.Column("judged_at", sa.Text(), nullable=True),
        sa.Column("instrument_prompt_hash", sa.Text(), nullable=True),
        sa.Column("rubric_version", sa.Text(), nullable=True),
        sa.Column("prompt_text", sa.Text(), nullable=True),
        sa.Column("output_text", sa.Text(), nullable=True),
        sa.Column("rationale", sa.Text(), nullable=True),
        sa.Column("judgment_type", sa.Text(), nullable=False),
        sa.Column("value", sa.Text(), nullable=False),
        sa.Column("raw_value", sa.Text(), nullable=True),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("generator_family", sa.Text(), nullable=True),
        sa.Column("campaign_id", sa.Text(), nullable=True),
        sa.Column("bench_commit", sa.Text(), nullable=True),
        sa.Column("pack_id", sa.Text(), nullable=True),
        sa.Column("judgment_manifest_id", sa.Text(), nullable=True),
        sa.Column("replay_group", sa.Text(), nullable=True),
        sa.Column("replay_index", sa.Integer(), server_default=sa.text("0"), nullable=False),
        sa.Column("run_id", sa.Text(), nullable=True),
        sa.Column("llm_call_id", sa.Text(), nullable=True),
        sa.Column("import_batch_id", sa.Text(), nullable=True),
        sa.Column("dedup_key", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "origin IN ('bench_import', 'public_pack', 'learner_run')",
            name=op.f("ck_verdict_origin"),
        ),
        sa.CheckConstraint("role IN ('A', 'B', 'C')", name=op.f("ck_verdict_role")),
        sa.CheckConstraint(
            "judgment_type IN ('binary', 'pairwise', 'ordinal')",
            name=op.f("ck_verdict_judgment_type"),
        ),
        sa.CheckConstraint(
            "(judgment_type = 'binary' AND value IN ('true', 'false', 'undecidable', 'invalid'))"
            " OR (judgment_type = 'pairwise' AND value IN ('A', 'B', 'tie', 'invalid'))"
            " OR (judgment_type = 'ordinal' AND (value = 'invalid'"
            " OR CAST(CAST(value AS INTEGER) AS TEXT) = value))",
            name=op.f("ck_verdict_value"),
        ),
        sa.CheckConstraint("replay_index >= 0", name=op.f("ck_verdict_replay_index")),
        _item_fk("verdict"),
        _fk("verdict", "judgment_manifest_id", "judgment_manifest"),
        _fk("verdict", "import_batch_id", "import_batch"),
        _pk("verdict", "id"),
        sa.UniqueConstraint("dedup_key", name="uq_verdict_dedup_key"),
    )
    op.create_index("ix_verdict_dataset_id_item_key", "verdict", ["dataset_id", "item_key"])
    op.create_table(
        "label",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("dataset_id", sa.Text(), nullable=False),
        sa.Column("item_key", sa.Text(), nullable=False),
        sa.Column("author", sa.Text(), nullable=False),
        sa.Column("value", sa.Text(), nullable=False),
        sa.Column("labeled_at", sa.Text(), nullable=True),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("bench_commit", sa.Text(), nullable=False),
        sa.Column("import_batch_id", sa.Text(), nullable=False),
        sa.Column("dedup_key", sa.Text(), nullable=False),
        sa.CheckConstraint(HUMAN_VALUES, name=op.f("ck_label_value")),
        _item_fk("label"),
        _fk("label", "author", "annotator"),
        _fk("label", "import_batch_id", "import_batch"),
        _pk("label", "id"),
        sa.UniqueConstraint("dedup_key", name="uq_label_dedup_key"),
    )
    op.create_index("ix_label_dataset_id_item_key", "label", ["dataset_id", "item_key"])
    op.create_table(
        "annotation",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("dataset_id", sa.Text(), nullable=False),
        sa.Column("item_key", sa.Text(), nullable=False),
        sa.Column("annotator_id", sa.Text(), nullable=False),
        sa.Column("value", sa.Text(), nullable=False),
        sa.Column("critique", sa.Text(), nullable=True),
        sa.Column("rubric_version", sa.Text(), nullable=True),
        sa.Column("annotated_at", sa.Text(), nullable=True),
        sa.Column("blind", sa.Boolean(), nullable=True),
        sa.Column("import_batch_id", sa.Text(), nullable=True),
        sa.Column("dedup_key", sa.Text(), nullable=False),
        sa.CheckConstraint(HUMAN_VALUES, name=op.f("ck_annotation_value")),
        _item_fk("annotation"),
        _fk("annotation", "annotator_id", "annotator"),
        _fk("annotation", "import_batch_id", "import_batch"),
        _pk("annotation", "id"),
        sa.UniqueConstraint("dedup_key", name="uq_annotation_dedup_key"),
    )
    op.create_index("ix_annotation_dataset_id_item_key", "annotation", ["dataset_id", "item_key"])
    op.create_table(
        "calibration_report",
        sa.Column("id", sa.Text(), nullable=False),
        sa.Column("campaign_id", sa.Text(), nullable=False),
        sa.Column("bench_commit", sa.Text(), nullable=False),
        sa.Column("report", sa.Text(), nullable=False),
        sa.Column("import_batch_id", sa.Text(), nullable=False),
        sa.Column("created_at", sa.Text(), nullable=False),
        _fk("calibration_report", "import_batch_id", "import_batch"),
        _pk("calibration_report", "id"),
    )


def downgrade() -> None:
    for table in (
        "calibration_report",
        "annotation",
        "label",
        "verdict",
        "judgment_manifest",
        "annotator",
        "item",
        "import_batch",
        "dataset",
    ):
        op.drop_table(table)

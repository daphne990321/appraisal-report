"""core tables

事務所、成員、案件、估價模型、事務所設定、本所案例、稽核紀錄。
稽核紀錄用觸發器擋掉修改與刪除。

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-05
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_UUID_DEFAULT = sa.text("gen_random_uuid()")


def _id_column() -> sa.Column[postgresql.UUID]:
    return sa.Column(
        "id", postgresql.UUID(as_uuid=True), server_default=_UUID_DEFAULT, nullable=False
    )


def _timestamp_columns() -> list[sa.Column[sa.DateTime]]:
    return [
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
    ]


def _member_fk(table: str, column: str) -> sa.ForeignKeyConstraint:
    return sa.ForeignKeyConstraint(
        ["office_id", column],
        ["members.office_id", "members.id"],
        name=op.f(f"fk_{table}_{column}_members"),
    )


def upgrade() -> None:
    op.create_table(
        "offices",
        _id_column(),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("edition", sa.Text(), server_default=sa.text("'personal'"), nullable=False),
        *_timestamp_columns(),
        sa.CheckConstraint(
            "edition IN ('personal', 'enterprise')", name=op.f("ck_offices_edition")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_offices")),
    )

    op.create_table(
        "members",
        _id_column(),
        sa.Column("office_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("email", sa.Text(), nullable=False),
        sa.Column("display_name", sa.Text(), nullable=False),
        sa.Column("role", sa.Text(), nullable=False),
        sa.Column("active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("cert_no", sa.Text(), nullable=True),
        *_timestamp_columns(),
        sa.CheckConstraint("email = lower(email)", name=op.f("ck_members_email_lowercase")),
        sa.CheckConstraint(
            "role IN ('appraiser', 'assistant', 'manager')", name=op.f("ck_members_role")
        ),
        sa.ForeignKeyConstraint(
            ["office_id"], ["offices.id"], name=op.f("fk_members_office_id_offices")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_members")),
        sa.UniqueConstraint("email", name=op.f("uq_members_email")),
        sa.UniqueConstraint("office_id", "id", name=op.f("uq_members_office_id_id")),
    )

    op.create_table(
        "cases",
        _id_column(),
        sa.Column("office_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("case_no", sa.Text(), nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("data", postgresql.JSONB(), nullable=False),
        sa.Column("schema_version", sa.Integer(), nullable=False),
        sa.Column("version", sa.Integer(), server_default=sa.text("1"), nullable=False),
        sa.Column("stage", sa.Text(), server_default=sa.text("'intake'"), nullable=False),
        sa.Column("status", sa.Text(), server_default=sa.text("'active'"), nullable=False),
        sa.Column("due_date", sa.Date(), nullable=True),
        sa.Column("assignee_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("appraiser_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("private_owner_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("handoff_note", sa.Text(), nullable=True),
        sa.Column("handoff_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("handoff_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("signed", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("signed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("signed_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), nullable=False),
        *_timestamp_columns(),
        sa.CheckConstraint(
            "stage IN ('intake', 'docs', 'survey', 'comps', 'calc', 'decide', 'deliver')",
            name=op.f("ck_cases_stage"),
        ),
        sa.CheckConstraint(
            "status IN ('active', 'review', 'returned', 'hold', 'cancelled')",
            name=op.f("ck_cases_status"),
        ),
        sa.CheckConstraint(
            "char_length(handoff_note) <= 500", name=op.f("ck_cases_handoff_note_length")
        ),
        sa.ForeignKeyConstraint(
            ["office_id"], ["offices.id"], name=op.f("fk_cases_office_id_offices")
        ),
        _member_fk("cases", "assignee_id"),
        _member_fk("cases", "appraiser_id"),
        _member_fk("cases", "private_owner_id"),
        _member_fk("cases", "handoff_by"),
        _member_fk("cases", "signed_by"),
        _member_fk("cases", "created_by"),
        _member_fk("cases", "updated_by"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_cases")),
        sa.UniqueConstraint("office_id", "case_no", name=op.f("uq_cases_office_id_case_no")),
    )
    op.create_index("ix_cases_office_id_stage", "cases", ["office_id", "stage"])
    op.create_index("ix_cases_office_id_assignee_id", "cases", ["office_id", "assignee_id"])
    op.create_index("ix_cases_office_id_due_date", "cases", ["office_id", "due_date"])

    op.create_table(
        "models",
        _id_column(),
        sa.Column("office_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("model_key", sa.Text(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("data", postgresql.JSONB(), nullable=False),
        sa.Column("version", sa.Integer(), server_default=sa.text("1"), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), nullable=False),
        *_timestamp_columns(),
        sa.ForeignKeyConstraint(
            ["office_id"], ["offices.id"], name=op.f("fk_models_office_id_offices")
        ),
        _member_fk("models", "created_by"),
        _member_fk("models", "updated_by"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_models")),
        sa.UniqueConstraint("office_id", "model_key", name=op.f("uq_models_office_id_model_key")),
    )

    op.create_table(
        "office_settings",
        sa.Column("office_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("data", postgresql.JSONB(), nullable=False),
        sa.Column("version", sa.Integer(), server_default=sa.text("1"), nullable=False),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["office_id"], ["offices.id"], name=op.f("fk_office_settings_office_id_offices")
        ),
        _member_fk("office_settings", "updated_by"),
        sa.PrimaryKeyConstraint("office_id", name=op.f("pk_office_settings")),
    )

    op.create_table(
        "office_comparables",
        _id_column(),
        sa.Column("office_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("data", postgresql.JSONB(), nullable=False),
        sa.Column("version", sa.Integer(), server_default=sa.text("1"), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), nullable=False),
        *_timestamp_columns(),
        sa.ForeignKeyConstraint(
            ["office_id"], ["offices.id"], name=op.f("fk_office_comparables_office_id_offices")
        ),
        _member_fk("office_comparables", "created_by"),
        _member_fk("office_comparables", "updated_by"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_office_comparables")),
    )

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("office_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("actor_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("via_ai", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("entity_type", sa.Text(), nullable=False),
        sa.Column("entity_id", sa.Text(), nullable=False),
        sa.Column("action", sa.Text(), nullable=False),
        sa.Column("changes", postgresql.JSONB(), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.ForeignKeyConstraint(
            ["office_id"], ["offices.id"], name=op.f("fk_audit_logs_office_id_offices")
        ),
        _member_fk("audit_logs", "actor_id"),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_audit_logs")),
    )
    op.create_index(
        "ix_audit_logs_office_id_entity_type_entity_id",
        "audit_logs",
        ["office_id", "entity_type", "entity_id"],
    )

    # 稽核紀錄永不改寫：不論從哪個入口，修改與刪除都會被資料庫擋下
    op.execute(
        """
        CREATE FUNCTION audit_logs_append_only() RETURNS trigger AS $$
        BEGIN
            RAISE EXCEPTION 'audit_logs is append-only: % is not allowed', TG_OP;
        END;
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE TRIGGER audit_logs_append_only
        BEFORE UPDATE OR DELETE ON audit_logs
        FOR EACH ROW EXECUTE FUNCTION audit_logs_append_only()
        """
    )
    # TRUNCATE 不經過逐列觸發器，要另外用語句層級的觸發器擋
    op.execute(
        """
        CREATE TRIGGER audit_logs_append_only_truncate
        BEFORE TRUNCATE ON audit_logs
        FOR EACH STATEMENT EXECUTE FUNCTION audit_logs_append_only()
        """
    )


def downgrade() -> None:
    op.execute("DROP TRIGGER audit_logs_append_only_truncate ON audit_logs")
    op.execute("DROP TRIGGER audit_logs_append_only ON audit_logs")
    op.execute("DROP FUNCTION audit_logs_append_only()")
    op.drop_table("audit_logs")
    op.drop_table("office_comparables")
    op.drop_table("office_settings")
    op.drop_table("models")
    op.drop_table("cases")
    op.drop_table("members")
    op.drop_table("offices")

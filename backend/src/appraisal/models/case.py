"""案件。案件文件放在 data，常用來篩選與排序的欄位獨立成欄。"""

import uuid
from datetime import date, datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    Text,
    UniqueConstraint,
    false,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from appraisal.db import Base
from appraisal.models.mixins import IdMixin, TimestampMixin


def _member_fk(column: str) -> ForeignKeyConstraint:
    """成員欄位的複合外鍵：別的事務所的成員 id 寫不進來。"""
    return ForeignKeyConstraint(
        ["office_id", column],
        ["members.office_id", "members.id"],
        name=f"fk_cases_{column}_members",
    )


class Case(IdMixin, TimestampMixin, Base):
    __tablename__ = "cases"
    __table_args__ = (
        UniqueConstraint("office_id", "case_no"),
        CheckConstraint(
            "stage IN ('intake', 'docs', 'survey', 'comps', 'calc', 'decide', 'deliver')",
            name="stage",
        ),
        CheckConstraint(
            "status IN ('active', 'review', 'returned', 'hold', 'cancelled')", name="status"
        ),
        CheckConstraint("char_length(handoff_note) <= 500", name="handoff_note_length"),
        _member_fk("assignee_id"),
        _member_fk("appraiser_id"),
        _member_fk("private_owner_id"),
        _member_fk("handoff_by"),
        _member_fk("signed_by"),
        _member_fk("created_by"),
        _member_fk("updated_by"),
        Index("ix_cases_office_id_stage", "office_id", "stage"),
        Index("ix_cases_office_id_assignee_id", "office_id", "assignee_id"),
        Index("ix_cases_office_id_due_date", "office_id", "due_date"),
    )

    office_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("offices.id"), nullable=False
    )
    case_no: Mapped[str] = mapped_column(Text, nullable=False)
    kind: Mapped[str] = mapped_column(Text, nullable=False)
    data: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    schema_version: Mapped[int] = mapped_column(Integer, nullable=False)
    # 樂觀鎖；只在 data 或 signed 改變時加 1
    version: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("1"))
    stage: Mapped[str] = mapped_column(Text, nullable=False, server_default=text("'intake'"))
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default=text("'active'"))
    due_date: Mapped[date | None] = mapped_column(Date)
    assignee_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    appraiser_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    # 私人案件的擁有者：個人版升級成企業版時，舊案件先是私人的，只有擁有者看得到；
    # 擁有者把它移進事務所共用空間時改成空值
    private_owner_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    handoff_note: Mapped[str | None] = mapped_column(Text)
    handoff_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    handoff_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    signed: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=false())
    signed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    signed_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    updated_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)

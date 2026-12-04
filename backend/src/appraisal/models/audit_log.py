"""稽核紀錄。只能新增：資料庫的觸發器會擋掉修改與刪除。"""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Identity,
    Index,
    Text,
    false,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from appraisal.db import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"
    __table_args__ = (
        ForeignKeyConstraint(
            ["office_id", "actor_id"],
            ["members.office_id", "members.id"],
            name="fk_audit_logs_actor_id_members",
        ),
        Index(
            "ix_audit_logs_office_id_entity_type_entity_id", "office_id", "entity_type", "entity_id"
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    office_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("offices.id"), nullable=False
    )
    # 系統排程等沒有成員的操作是空值
    actor_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    via_ai: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=false())
    entity_type: Mapped[str] = mapped_column(Text, nullable=False)
    # 用文字存，office_settings 這類沒有 uuid 的也能放
    entity_id: Mapped[str] = mapped_column(Text, nullable=False)
    action: Mapped[str] = mapped_column(Text, nullable=False)
    changes: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

"""事務所成員。成員只能停用，不能刪除。"""

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Text,
    UniqueConstraint,
    true,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from appraisal.db import Base
from appraisal.models.mixins import IdMixin, TimestampMixin


class Member(IdMixin, TimestampMixin, Base):
    __tablename__ = "members"
    __table_args__ = (
        UniqueConstraint("email"),
        # 給其他表的複合外鍵用：(office_id, id) 要先是唯一的
        UniqueConstraint("office_id", "id"),
        CheckConstraint("email = lower(email)", name="email_lowercase"),
        CheckConstraint("role IN ('appraiser', 'assistant', 'manager')", name="role"),
    )

    office_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("offices.id"), nullable=False
    )
    email: Mapped[str] = mapped_column(Text, nullable=False)
    display_name: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(Text, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=true())
    cert_no: Mapped[str | None] = mapped_column(Text)
    license_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

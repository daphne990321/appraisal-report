"""本所案例：一列是一筆案例。"""

import uuid
from typing import Any

from sqlalchemy import ForeignKey, ForeignKeyConstraint, Integer, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from appraisal.db import Base
from appraisal.models.mixins import IdMixin, TimestampMixin


class OfficeComparable(IdMixin, TimestampMixin, Base):
    __tablename__ = "office_comparables"
    __table_args__ = (
        ForeignKeyConstraint(
            ["office_id", "created_by"],
            ["members.office_id", "members.id"],
            name="fk_office_comparables_created_by_members",
        ),
        ForeignKeyConstraint(
            ["office_id", "updated_by"],
            ["members.office_id", "members.id"],
            name="fk_office_comparables_updated_by_members",
        ),
    )

    office_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("offices.id"), nullable=False
    )
    data: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("1"))
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    updated_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)

"""估價模型（資料表 models）。類別叫 ValuationModel，避免和 SQLAlchemy 的 model 混在一起。"""

import uuid
from typing import Any

from sqlalchemy import ForeignKey, ForeignKeyConstraint, Integer, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from appraisal.db import Base
from appraisal.models.mixins import IdMixin, TimestampMixin


class ValuationModel(IdMixin, TimestampMixin, Base):
    __tablename__ = "models"
    __table_args__ = (
        UniqueConstraint("office_id", "model_key"),
        ForeignKeyConstraint(
            ["office_id", "created_by"],
            ["members.office_id", "members.id"],
            name="fk_models_created_by_members",
        ),
        ForeignKeyConstraint(
            ["office_id", "updated_by"],
            ["members.office_id", "members.id"],
            name="fk_models_updated_by_members",
        ),
    )

    office_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("offices.id"), nullable=False
    )
    # 案件文件的 modelId，例如 m1
    model_key: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    data: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("1"))
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    updated_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)

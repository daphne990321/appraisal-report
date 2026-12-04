"""事務所。"""

from sqlalchemy import CheckConstraint, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from appraisal.db import Base
from appraisal.models.mixins import IdMixin, TimestampMixin


class Office(IdMixin, TimestampMixin, Base):
    __tablename__ = "offices"
    __table_args__ = (CheckConstraint("edition IN ('personal', 'enterprise')", name="edition"),)

    name: Mapped[str] = mapped_column(Text, nullable=False)
    edition: Mapped[str] = mapped_column(Text, nullable=False, server_default=text("'personal'"))

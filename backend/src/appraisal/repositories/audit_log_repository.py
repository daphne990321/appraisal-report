"""稽核紀錄。只能新增與查詢；沒有修改、刪除，也沒有依 id 取單筆的方法。"""

import uuid
from collections.abc import Sequence

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from appraisal.actor import Actor
from appraisal.models.audit_log import AuditLog


class AuditLogRepository:
    def __init__(self, session: AsyncSession, actor: Actor) -> None:
        self._session = session
        self._actor = actor

    @property
    def office_id(self) -> uuid.UUID:
        return self._actor.office_id

    def _select(self) -> Select[AuditLog]:
        """已帶 office_id 條件的查詢。"""
        return select(AuditLog).where(AuditLog.office_id == self.office_id)

    async def add(self, entry: AuditLog) -> AuditLog:
        """新增一筆。office_id 設成綁定的事務所；entry 已帶別的事務所時丟出 ValueError。"""
        if entry.office_id is not None and entry.office_id != self.office_id:
            raise ValueError("entity belongs to a different office")
        entry.office_id = self.office_id
        self._session.add(entry)
        await self._session.flush()
        return entry

    async def list_for(self, entity_type: str, entity_id: str) -> Sequence[AuditLog]:
        """某個對象的歷程，依寫入順序。"""
        result = await self._session.scalars(
            self._select()
            .where(AuditLog.entity_type == entity_type, AuditLog.entity_id == entity_id)
            .order_by(AuditLog.id)
        )
        return result.all()

"""事務所本身。Office 沒有 office_id 欄位，用 id 對應綁定的事務所。"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from appraisal.actor import Actor
from appraisal.models.office import Office


class OfficeRepository:
    def __init__(self, session: AsyncSession, actor: Actor) -> None:
        self._session = session
        self._actor = actor

    async def get_current(self) -> Office | None:
        """只讀綁定的事務所。"""
        result = await self._session.execute(
            select(Office).where(Office.id == self._actor.office_id)
        )
        return result.scalar_one_or_none()

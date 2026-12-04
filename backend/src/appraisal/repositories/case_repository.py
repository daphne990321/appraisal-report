"""案件。"""

import uuid
from typing import Any, cast

from sqlalchemy import CursorResult, delete

from appraisal.models.case import Case
from appraisal.repositories.base import OfficeScopedRepository


class CaseRepository(OfficeScopedRepository[Case]):
    model = Case

    async def get_by_case_no(self, case_no: str) -> Case | None:
        result = await self._session.scalars(self._select().where(Case.case_no == case_no))
        return result.one_or_none()

    async def delete(self, entity_id: uuid.UUID) -> int:
        """以 office_id 與 id 雙條件刪除，回傳刪除的筆數。"""
        result = await self._session.execute(
            delete(Case).where(Case.office_id == self.office_id, Case.id == entity_id)
        )
        await self._session.flush()
        return cast(CursorResult[Any], result).rowcount

"""案件。"""

import uuid
from typing import Any, cast

from sqlalchemy import ColumnElement, CursorResult, Select, delete, or_

from appraisal.models.case import Case
from appraisal.repositories.base import OfficeScopedRepository


class CaseRepository(OfficeScopedRepository[Case]):
    model = Case

    def _visible(self) -> ColumnElement[bool]:
        """共用案件，或是執行者自己的私人案件。"""
        return or_(Case.private_owner_id.is_(None), Case.private_owner_id == self._actor.member_id)

    def _select(self) -> Select[Case]:
        """事務所條件之外，再排除別人的私人案件。"""
        return super()._select().where(self._visible())

    async def get_by_case_no(self, case_no: str) -> Case | None:
        result = await self._session.scalars(self._select().where(Case.case_no == case_no))
        return result.one_or_none()

    async def delete(self, entity_id: uuid.UUID) -> int:
        """以 office_id 與 id 雙條件刪除（別人的私人案件刪不到），回傳刪除的筆數。"""
        result = await self._session.execute(
            delete(Case).where(
                Case.office_id == self.office_id, Case.id == entity_id, self._visible()
            )
        )
        await self._session.flush()
        return cast(CursorResult[Any], result).rowcount

"""本所案例。"""

import uuid
from typing import Any, cast

from sqlalchemy import CursorResult, delete

from appraisal.models.office_comparable import OfficeComparable
from appraisal.repositories.base import OfficeScopedRepository


class OfficeComparableRepository(OfficeScopedRepository[OfficeComparable]):
    model = OfficeComparable

    async def delete(self, entity_id: uuid.UUID) -> int:
        """以 office_id 與 id 雙條件刪除，回傳刪除的筆數。"""
        result = await self._session.execute(
            delete(OfficeComparable).where(
                OfficeComparable.office_id == self.office_id, OfficeComparable.id == entity_id
            )
        )
        await self._session.flush()
        return cast(CursorResult[Any], result).rowcount

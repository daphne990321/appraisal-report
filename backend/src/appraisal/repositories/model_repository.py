"""估價模型。"""

import uuid
from typing import Any, cast

from sqlalchemy import CursorResult, delete

from appraisal.models.valuation_model import ValuationModel
from appraisal.repositories.base import OfficeScopedRepository


class ModelRepository(OfficeScopedRepository[ValuationModel]):
    model = ValuationModel

    async def get_by_key(self, model_key: str) -> ValuationModel | None:
        return await self._session.scalar(
            self._select().where(ValuationModel.model_key == model_key)
        )

    async def delete(self, entity_id: uuid.UUID) -> int:
        """以 office_id 與 id 雙條件刪除，回傳刪除的筆數。"""
        result = await self._session.execute(
            delete(ValuationModel).where(
                ValuationModel.office_id == self.office_id, ValuationModel.id == entity_id
            )
        )
        await self._session.flush()
        return cast(CursorResult[Any], result).rowcount

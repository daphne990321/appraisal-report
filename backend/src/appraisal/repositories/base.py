"""綁定事務所的 Repository 基底。

建構子只收 Actor，不收 office_id，所以呼叫端無法傳錯事務所。
子類別新增的查詢一律從 self._select() 開始，不能繞過事務所條件。
"""

import uuid
from collections.abc import Sequence
from typing import Any, ClassVar, cast

from sqlalchemy import Select, inspect, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase

from appraisal.actor import Actor


class OfficeScopedRepository[ModelT: DeclarativeBase]:
    # 有 office_id 欄位的 model
    model: ClassVar[type[Any]]

    def __init__(self, session: AsyncSession, actor: Actor) -> None:
        self._session = session
        self._actor = actor

    @property
    def office_id(self) -> uuid.UUID:
        return self._actor.office_id

    def _select(self) -> Select[ModelT]:
        """已帶 office_id 條件的查詢。"""
        return select(self.model).where(self.model.office_id == self.office_id)

    async def get(self, entity_id: uuid.UUID) -> ModelT | None:
        primary_key = inspect(self.model).primary_key[0]
        result = await self._session.scalars(self._select().where(primary_key == entity_id))
        return result.one_or_none()

    async def list(self) -> Sequence[ModelT]:
        result = await self._session.scalars(self._select())
        return result.all()

    async def add(self, entity: ModelT) -> ModelT:
        """新增一筆。office_id 設成綁定的事務所；entity 已帶別的事務所時丟出 ValueError。"""
        current = cast(Any, entity).office_id
        if current is not None and current != self.office_id:
            raise ValueError("entity belongs to a different office")
        cast(Any, entity).office_id = self.office_id
        self._session.add(entity)
        await self._session.flush()
        return entity

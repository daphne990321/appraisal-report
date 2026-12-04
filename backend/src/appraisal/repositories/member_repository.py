"""事務所成員。成員只能停用，沒有刪除方法。"""

from appraisal.models.member import Member
from appraisal.repositories.base import OfficeScopedRepository


class MemberRepository(OfficeScopedRepository[Member]):
    model = Member

    async def get_by_email(self, email: str) -> Member | None:
        """只在本所內找。email 在資料庫存小寫，所以先轉小寫。"""
        result = await self._session.scalars(self._select().where(Member.email == email.lower()))
        return result.one_or_none()

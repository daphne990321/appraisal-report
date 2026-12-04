"""事務所設定。每個事務所一列。"""

from appraisal.models.office_settings import OfficeSettings
from appraisal.repositories.base import OfficeScopedRepository


class OfficeSettingsRepository(OfficeScopedRepository[OfficeSettings]):
    model = OfficeSettings

    async def get_current(self) -> OfficeSettings | None:
        """只讀綁定事務所的設定。"""
        result = await self._session.scalars(self._select())
        return result.one_or_none()

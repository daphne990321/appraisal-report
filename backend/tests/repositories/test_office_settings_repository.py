"""OfficeSettingsRepository 的事務所隔離。"""

from sqlalchemy.ext.asyncio import AsyncSession

from appraisal.models.office_settings import OfficeSettings
from appraisal.repositories.office_settings_repository import OfficeSettingsRepository
from tests.fixtures.offices import TwoOffices


async def test_get_current_reads_only_the_bound_office_settings(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    repo_a = OfficeSettingsRepository(db_session, offices.a.manager)
    repo_b = OfficeSettingsRepository(db_session, offices.b.manager)
    assert await repo_a.get_current() is None, "settings should not exist before add"

    await repo_a.add(OfficeSettings(data={"name": "A"}, updated_by=offices.a.manager.member_id))

    current = await repo_a.get_current()
    assert current is not None, "office A should read its settings"
    assert current.data == {"name": "A"}, "office A should read its own data"
    assert await repo_b.get_current() is None, "office B should not read office A settings"


async def test_get_and_list_do_not_expose_other_office_settings(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    await OfficeSettingsRepository(db_session, offices.a.manager).add(OfficeSettings(data={}))
    repo_b = OfficeSettingsRepository(db_session, offices.b.manager)

    assert await repo_b.get(offices.a.office_id) is None, (
        "office B should not get office A settings"
    )
    assert list(await repo_b.list()) == [], "office B should not list office A settings"

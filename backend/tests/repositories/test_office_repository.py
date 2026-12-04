"""OfficeRepository 只讀綁定的事務所。"""

from sqlalchemy.ext.asyncio import AsyncSession

from appraisal.repositories.office_repository import OfficeRepository
from tests.fixtures.offices import TwoOffices


async def test_get_current_returns_only_the_bound_office(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    office_a = await OfficeRepository(db_session, offices.a.manager).get_current()
    office_b = await OfficeRepository(db_session, offices.b.manager).get_current()

    assert office_a is not None
    assert office_a.id == offices.a.office_id, "office A actor should read office A"
    assert office_b is not None
    assert office_b.id == offices.b.office_id, "office B actor should read office B"

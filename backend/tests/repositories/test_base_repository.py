"""OfficeScopedRepository.add 的規則。"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from appraisal.models.member import Member
from appraisal.repositories.member_repository import MemberRepository
from tests.fixtures.offices import TwoOffices


async def test_add_rejects_an_entity_that_belongs_to_another_office(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    member = Member(
        office_id=offices.a.office_id,
        email="x@example.test",
        display_name="X",
        role="assistant",
    )

    with pytest.raises(ValueError, match="different office"):
        await MemberRepository(db_session, offices.b.manager).add(member)

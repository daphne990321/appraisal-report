"""MemberRepository 只看得到本所成員。"""

from sqlalchemy.ext.asyncio import AsyncSession

from appraisal.models.member import Member
from appraisal.repositories.member_repository import MemberRepository
from tests.fixtures.offices import TwoOffices


async def test_get_returns_own_member_but_not_other_office_member(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    own = await MemberRepository(db_session, offices.a.manager).get(offices.a.appraiser.member_id)
    other = await MemberRepository(db_session, offices.b.manager).get(offices.a.appraiser.member_id)

    assert own is not None, "office A actor should read its own member"
    assert other is None, "office B actor should not read an office A member"


async def test_list_returns_only_own_office_members(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    members = await MemberRepository(db_session, offices.b.manager).list()

    assert len(members) == 3, "each office has three members"
    assert {m.office_id for m in members} == {offices.b.office_id}, (
        "office B actor should list only office B members"
    )


async def test_get_by_email_lowercases_input_and_stays_inside_the_office(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    own = await MemberRepository(db_session, offices.a.manager).get_by_email(
        "Appraiser.A@Example.Test"
    )
    other = await MemberRepository(db_session, offices.b.manager).get_by_email(
        "appraiser.a@example.test"
    )

    assert own is not None, "lookup should ignore the case of the email"
    assert other is None, "office B actor should not find an office A email"


async def test_add_sets_the_bound_office(db_session: AsyncSession, offices: TwoOffices) -> None:
    member = await MemberRepository(db_session, offices.a.manager).add(
        Member(email="new@example.test", display_name="New", role="assistant")
    )

    assert member.office_id == offices.a.office_id, "add should set the bound office"

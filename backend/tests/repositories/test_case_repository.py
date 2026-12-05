"""CaseRepository 的事務所隔離。"""

from sqlalchemy.ext.asyncio import AsyncSession

from appraisal.repositories.case_repository import CaseRepository
from tests.fixtures.offices import TwoOffices
from tests.repositories.helpers import new_case


async def test_add_sets_office_and_database_defaults(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    case = await CaseRepository(db_session, offices.a.appraiser).add(new_case(offices.a.appraiser))

    assert case.office_id == offices.a.office_id, "add should set the bound office"
    assert case.stage == "intake", "stage should default to intake"
    assert case.version == 1, "version should default to 1"


async def test_get_and_list_do_not_expose_other_office_cases(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    case = await CaseRepository(db_session, offices.a.appraiser).add(new_case(offices.a.appraiser))
    repo_b = CaseRepository(db_session, offices.b.appraiser)

    assert await repo_b.get(case.id) is None, "office B should not get an office A case"
    assert list(await repo_b.list()) == [], "office B should not list office A cases"


async def test_get_by_case_no_stays_inside_the_office(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    await CaseRepository(db_session, offices.a.appraiser).add(new_case(offices.a.appraiser))

    own = await CaseRepository(db_session, offices.a.assistant).get_by_case_no("115-001")
    other = await CaseRepository(db_session, offices.b.assistant).get_by_case_no("115-001")

    assert own is not None, "office A should find its case number"
    assert other is None, "office B should not find an office A case number"


async def test_same_case_no_is_allowed_in_different_offices(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    await CaseRepository(db_session, offices.a.appraiser).add(new_case(offices.a.appraiser))
    case_b = await CaseRepository(db_session, offices.b.appraiser).add(
        new_case(offices.b.appraiser)
    )

    assert case_b.case_no == "115-001", "case numbers are unique per office only"


async def test_delete_removes_own_case_but_zero_rows_for_other_office(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    repo_a = CaseRepository(db_session, offices.a.appraiser)
    case = await repo_a.add(new_case(offices.a.appraiser))

    assert await CaseRepository(db_session, offices.b.manager).delete(case.id) == 0, (
        "office B should delete zero rows of office A"
    )
    assert await repo_a.delete(case.id) == 1, "office A should delete its own case"


async def test_private_case_is_visible_only_to_its_owner(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    owner = offices.a.appraiser
    case = await CaseRepository(db_session, owner).add(
        new_case(owner, private_owner_id=owner.member_id)
    )
    colleague = CaseRepository(db_session, offices.a.assistant)
    mine = CaseRepository(db_session, owner)

    assert await colleague.get(case.id) is None, "a colleague should not get a private case"
    assert list(await colleague.list()) == [], "a colleague should not list a private case"
    assert await colleague.get_by_case_no("115-001") is None, (
        "a colleague should not find a private case by number"
    )
    assert await mine.get(case.id) is not None, "the owner should get the private case"
    assert len(await mine.list()) == 1, "the owner should list the private case"


async def test_private_case_cannot_be_deleted_by_a_colleague(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    owner = offices.a.appraiser
    case = await CaseRepository(db_session, owner).add(
        new_case(owner, private_owner_id=owner.member_id)
    )

    assert await CaseRepository(db_session, offices.a.manager).delete(case.id) == 0, (
        "a colleague should delete zero rows of a private case"
    )
    assert await CaseRepository(db_session, owner).delete(case.id) == 1, (
        "the owner should delete the private case"
    )


async def test_shared_case_is_visible_to_every_member_of_the_office(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    case = await CaseRepository(db_session, offices.a.appraiser).add(new_case(offices.a.appraiser))

    assert await CaseRepository(db_session, offices.a.manager).get(case.id) is not None, (
        "a shared case should be visible to other members of the same office"
    )

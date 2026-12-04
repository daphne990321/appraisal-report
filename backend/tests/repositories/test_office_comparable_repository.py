"""OfficeComparableRepository 的事務所隔離。"""

from sqlalchemy.ext.asyncio import AsyncSession

from appraisal.actor import Actor
from appraisal.models.office_comparable import OfficeComparable
from appraisal.repositories.office_comparable_repository import OfficeComparableRepository
from tests.fixtures.offices import TwoOffices


def _new_comparable(actor: Actor) -> OfficeComparable:
    return OfficeComparable(
        data={"price": 1}, created_by=actor.member_id, updated_by=actor.member_id
    )


async def test_get_and_list_do_not_expose_other_office_comparables(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    comparable = await OfficeComparableRepository(db_session, offices.a.appraiser).add(
        _new_comparable(offices.a.appraiser)
    )
    repo_b = OfficeComparableRepository(db_session, offices.b.appraiser)

    assert await repo_b.get(comparable.id) is None, "office B should not get an office A comparable"
    assert list(await repo_b.list()) == [], "office B should not list office A comparables"


async def test_delete_removes_own_comparable_but_zero_rows_for_other_office(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    repo_a = OfficeComparableRepository(db_session, offices.a.appraiser)
    comparable = await repo_a.add(_new_comparable(offices.a.appraiser))

    assert (
        await OfficeComparableRepository(db_session, offices.b.appraiser).delete(comparable.id) == 0
    ), "office B should delete zero rows of office A"
    assert await repo_a.delete(comparable.id) == 1, "office A should delete its own comparable"

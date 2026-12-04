"""ModelRepository 的事務所隔離。"""

from sqlalchemy.ext.asyncio import AsyncSession

from appraisal.actor import Actor
from appraisal.models.valuation_model import ValuationModel
from appraisal.repositories.model_repository import ModelRepository
from tests.fixtures.offices import TwoOffices


def _new_model(actor: Actor) -> ValuationModel:
    return ValuationModel(
        model_key="m1",
        name="Model 1",
        data={},
        created_by=actor.member_id,
        updated_by=actor.member_id,
    )


async def test_get_list_and_get_by_key_do_not_expose_other_office_models(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    model = await ModelRepository(db_session, offices.a.manager).add(_new_model(offices.a.manager))
    repo_b = ModelRepository(db_session, offices.b.manager)

    assert await repo_b.get(model.id) is None, "office B should not get an office A model"
    assert list(await repo_b.list()) == [], "office B should not list office A models"
    assert await repo_b.get_by_key("m1") is None, "office B should not find an office A key"
    assert await ModelRepository(db_session, offices.a.manager).get_by_key("m1") is not None, (
        "office A should find its own key"
    )


async def test_delete_removes_own_model_but_zero_rows_for_other_office(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    repo_a = ModelRepository(db_session, offices.a.manager)
    model = await repo_a.add(_new_model(offices.a.manager))

    assert await ModelRepository(db_session, offices.b.manager).delete(model.id) == 0, (
        "office B should delete zero rows of office A"
    )
    assert await repo_a.delete(model.id) == 1, "office A should delete its own model"

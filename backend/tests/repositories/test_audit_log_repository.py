"""AuditLogRepository 的事務所隔離與排序。"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from appraisal.models.audit_log import AuditLog
from appraisal.repositories.audit_log_repository import AuditLogRepository
from tests.fixtures.offices import TwoOffices


async def test_list_for_returns_entries_in_write_order(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    repo = AuditLogRepository(db_session, offices.a.appraiser)
    actor_id = offices.a.appraiser.member_id
    for action in ("create", "update", "sign"):
        await repo.add(
            AuditLog(actor_id=actor_id, entity_type="case", entity_id="c1", action=action)
        )
    await repo.add(AuditLog(actor_id=actor_id, entity_type="case", entity_id="c2", action="create"))

    entries = await repo.list_for("case", "c1")

    assert [e.action for e in entries] == ["create", "update", "sign"], (
        "entries should come back in write order"
    )


async def test_list_for_does_not_expose_other_office_entries(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    entry = await AuditLogRepository(db_session, offices.a.appraiser).add(
        AuditLog(entity_type="case", entity_id="c1", action="create")
    )
    repo_b = AuditLogRepository(db_session, offices.b.appraiser)

    assert list(await repo_b.list_for("case", "c1")) == [], (
        "office B should not list office A audit entries"
    )
    assert entry.office_id == offices.a.office_id, "add should set the bound office"


async def test_add_rejects_an_entry_that_belongs_to_another_office(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    entry = AuditLog(
        office_id=offices.a.office_id, entity_type="case", entity_id="c1", action="create"
    )

    with pytest.raises(ValueError, match="different office"):
        await AuditLogRepository(db_session, offices.b.appraiser).add(entry)


def test_repository_exposes_only_add_and_list_for() -> None:
    public = {name for name in dir(AuditLogRepository) if not name.startswith("_")}

    assert public == {"add", "list_for", "office_id"}, "audit log repository should stay minimal"

"""資料庫約束：同所保證、稽核只能新增、email 唯一。

預期失敗的語句包在 SAVEPOINT 中，失敗後外層 transaction 仍可使用。
"""

from typing import Any

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from appraisal.models.audit_log import AuditLog
from appraisal.models.member import Member
from appraisal.repositories.audit_log_repository import AuditLogRepository
from appraisal.repositories.case_repository import CaseRepository
from tests.fixtures.offices import TwoOffices
from tests.repositories.helpers import new_case


@pytest.mark.parametrize("column", ["assignee_id", "appraiser_id", "handoff_by", "signed_by"])
async def test_case_member_reference_from_another_office_is_rejected(
    db_session: AsyncSession, offices: TwoOffices, column: str
) -> None:
    references: dict[str, Any] = {column: offices.b.appraiser.member_id}
    case = new_case(offices.a.appraiser, **references)

    with pytest.raises(IntegrityError):
        async with db_session.begin_nested():
            await CaseRepository(db_session, offices.a.appraiser).add(case)


async def test_case_member_reference_from_the_same_office_and_null_are_accepted(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    repo = CaseRepository(db_session, offices.a.appraiser)

    with_assignee = await repo.add(
        new_case(offices.a.appraiser, "115-001", assignee_id=offices.a.assistant.member_id)
    )
    without_assignee = await repo.add(new_case(offices.a.appraiser, "115-002"))

    assert with_assignee.assignee_id == offices.a.assistant.member_id, "same office is accepted"
    assert without_assignee.assignee_id is None, "a null member reference is accepted"


async def test_case_created_by_from_another_office_is_rejected(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    case = new_case(offices.b.appraiser)

    with pytest.raises(IntegrityError):
        async with db_session.begin_nested():
            await CaseRepository(db_session, offices.a.appraiser).add(case)


async def test_audit_log_update_is_rejected(db_session: AsyncSession, offices: TwoOffices) -> None:
    entry = await AuditLogRepository(db_session, offices.a.appraiser).add(
        AuditLog(entity_type="case", entity_id="c1", action="create")
    )

    with pytest.raises(DBAPIError, match="append-only"):
        async with db_session.begin_nested():
            await db_session.execute(
                text("UPDATE audit_logs SET action = 'x' WHERE id = :id"), {"id": entry.id}
            )


async def test_audit_log_delete_is_rejected(db_session: AsyncSession, offices: TwoOffices) -> None:
    entry = await AuditLogRepository(db_session, offices.a.appraiser).add(
        AuditLog(entity_type="case", entity_id="c1", action="create")
    )

    with pytest.raises(DBAPIError, match="append-only"):
        async with db_session.begin_nested():
            await db_session.execute(
                text("DELETE FROM audit_logs WHERE id = :id"), {"id": entry.id}
            )


async def test_duplicate_member_email_is_rejected_across_offices(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    duplicate = Member(
        office_id=offices.b.office_id,
        email="appraiser.a@example.test",
        display_name="Dup",
        role="assistant",
    )

    with pytest.raises(IntegrityError):
        async with db_session.begin_nested():
            db_session.add(duplicate)
            await db_session.flush()


async def test_member_email_with_upper_case_is_rejected(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    member = Member(
        office_id=offices.a.office_id,
        email="Mixed@Example.Test",
        display_name="Mixed",
        role="assistant",
    )

    with pytest.raises(IntegrityError):
        async with db_session.begin_nested():
            db_session.add(member)
            await db_session.flush()


async def test_audit_log_truncate_is_rejected(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    with pytest.raises(DBAPIError, match="append-only"):
        async with db_session.begin_nested():
            await db_session.execute(text("TRUNCATE audit_logs"))


async def test_private_owner_from_another_office_is_rejected(
    db_session: AsyncSession, offices: TwoOffices
) -> None:
    repo = CaseRepository(db_session, offices.a.appraiser)
    with pytest.raises(IntegrityError):
        async with db_session.begin_nested():
            await repo.add(
                new_case(offices.a.appraiser, private_owner_id=offices.b.appraiser.member_id)
            )

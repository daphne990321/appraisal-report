"""在測試 transaction 中建立兩個事務所，各有估價師、助理、經營管理各一位。"""

import uuid
from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from appraisal.actor import Actor, Role
from appraisal.models.member import Member
from appraisal.models.office import Office


@dataclass(frozen=True, slots=True)
class OfficeActors:
    office_id: uuid.UUID
    appraiser: Actor
    assistant: Actor
    manager: Actor


@dataclass(frozen=True, slots=True)
class TwoOffices:
    a: OfficeActors
    b: OfficeActors


async def _create_office(session: AsyncSession, label: str) -> OfficeActors:
    office = Office(name=f"Office {label}")
    session.add(office)
    await session.flush()

    actors: dict[Role, Actor] = {}
    for role in Role:
        member = Member(
            office_id=office.id,
            email=f"{role.value}.{label.lower()}@example.test",
            display_name=f"{role.value} {label}",
            role=role.value,
        )
        session.add(member)
        await session.flush()
        actors[role] = Actor(member_id=member.id, office_id=office.id, role=role)

    return OfficeActors(
        office_id=office.id,
        appraiser=actors[Role.APPRAISER],
        assistant=actors[Role.ASSISTANT],
        manager=actors[Role.MANAGER],
    )


async def create_two_offices(session: AsyncSession) -> TwoOffices:
    return TwoOffices(a=await _create_office(session, "A"), b=await _create_office(session, "B"))

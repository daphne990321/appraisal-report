"""Repository 測試共用的建立資料函式。"""

from typing import Any

from appraisal.actor import Actor
from appraisal.models.case import Case


def new_case(actor: Actor, case_no: str = "115-001", **extra: Any) -> Case:
    return Case(
        case_no=case_no,
        kind="unit",
        data={"title": "t"},
        schema_version=1,
        created_by=actor.member_id,
        updated_by=actor.member_id,
        **extra,
    )

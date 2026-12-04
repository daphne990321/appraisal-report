"""操作者：這次請求是「哪個事務所的哪位成員」在做事。api、services、repositories 共用。"""

import uuid
from dataclasses import dataclass
from enum import StrEnum


class Role(StrEnum):
    APPRAISER = "appraiser"
    ASSISTANT = "assistant"
    MANAGER = "manager"


@dataclass(frozen=True, slots=True)
class Actor:
    member_id: uuid.UUID
    office_id: uuid.UUID
    role: Role
    # AI 代表 member_id 執行時為 True
    via_ai: bool = False

"""model 的登記處：在這裡匯入全部 model，讓 metadata 包含全部資料表（Alembic 的 env.py 會匯入）。"""

from appraisal.models.audit_log import AuditLog
from appraisal.models.case import Case
from appraisal.models.member import Member
from appraisal.models.office import Office
from appraisal.models.office_comparable import OfficeComparable
from appraisal.models.office_settings import OfficeSettings
from appraisal.models.valuation_model import ValuationModel

__all__ = [
    "AuditLog",
    "Case",
    "Member",
    "Office",
    "OfficeComparable",
    "OfficeSettings",
    "ValuationModel",
]

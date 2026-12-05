# Design：資料模型、帳號與身分（accounts-domain）第 1 段

## 參考

- steering：tech.md「分層」「案件文件」「多人同時作業」「多事務所隔離」「稽核紀錄」「Data Storage」；structure.md 命名規則、依賴方向。
- 舊版 schema：supabase/001_init.sql、006_case_mgmt.sql、008_handoff.sql（只參考欄位，不搬 RLS 與觸發器；觸發器的規則在第 2 段改成 Service 規則）。
- 已決定的待決問題：q-multi-office-person（一人一所）、q-model-key-and-deletion（文字代號）、q-own-cases-storage（逐筆資料表）、q-appraiser-license（不核對估價師身分）、q-edition-upgrade（升級後舊案件逐件選擇是否移入共用空間）。

## 檔案

```
backend/
├── alembic/versions/0002_core_tables.py
├── src/appraisal/
│   ├── actor.py                       # Actor 型別（services、repositories、api 共用）
│   ├── models/
│   │   ├── __init__.py                # 匯入全部 model
│   │   ├── mixins.py                  # 共用欄位：id、時間戳記
│   │   ├── office.py                  # Office
│   │   ├── member.py                  # Member
│   │   ├── case.py                    # Case
│   │   ├── valuation_model.py         # ValuationModel（資料表 models）
│   │   ├── office_settings.py         # OfficeSettings
│   │   ├── office_comparable.py       # OfficeComparable
│   │   └── audit_log.py               # AuditLog
│   └── repositories/
│       ├── __init__.py
│       ├── base.py                    # OfficeScopedRepository
│       ├── office_repository.py
│       ├── member_repository.py
│       ├── case_repository.py
│       ├── model_repository.py
│       ├── office_settings_repository.py
│       ├── office_comparable_repository.py
│       └── audit_log_repository.py
└── tests/
    ├── fixtures/offices.py            # 建立兩個事務所與成員的 helper
    └── repositories/test_*.py
```

`actor.py` 放在套件根目錄：它是 api、services、repositories 都會用的值型別，不屬於任何一層。它只依賴標準函式庫。

## 資料表

共用：主鍵 `id uuid`，預設 `gen_random_uuid()`（PostgreSQL 17 內建）。`created_at`、`updated_at` 是 `timestamptz not null default now()`。`updated_at` 由 Repository 在更新時設定，不用觸發器。

### offices

| 欄位 | 型別 | 說明 |
|---|---|---|
| id | uuid PK | |
| name | text not null | 事務所名稱 |
| edition | text not null default 'personal' | `personal`、`enterprise`（check） |
| created_at, updated_at | timestamptz | |

印在報告上的事務所資料（開業證書字號、公會等）放在 `office_settings.data`，不放這裡。

### members

| 欄位 | 型別 | 說明 |
|---|---|---|
| id | uuid PK | |
| office_id | uuid not null FK offices | |
| email | text not null | 存小寫；**全站唯一**（一人一所） |
| display_name | text not null | |
| role | text not null | `appraiser`、`assistant`、`manager`（check） |
| active | boolean not null default true | |
| cert_no | text null | 估價師證書字號 |
| created_at, updated_at | | |

約束：`uq_members_email`；`uq_members_office_id_id (office_id, id)`，給其他表的複合外鍵用；check `email = lower(email)`。

### cases

| 欄位 | 型別 | 說明 |
|---|---|---|
| id | uuid PK | |
| office_id | uuid not null FK offices | |
| case_no | text not null | 民國年-流水號；`uq_cases_office_id_case_no` |
| kind | text not null | 標的類型（unit、house、land…），清單篩選用 |
| data | jsonb not null | 案件文件 |
| schema_version | integer not null | 案件文件的 schema 版本 |
| version | integer not null default 1 | 樂觀鎖；只在 data 或 signed 改變時加 1（第 2 段） |
| stage | text not null default 'intake' | check：intake、docs、survey、comps、calc、decide、deliver |
| status | text not null default 'active' | check：active、review、returned、hold、cancelled |
| due_date | date null | |
| assignee_id | uuid null | 負責人 |
| appraiser_id | uuid null | 負責估價師 |
| private_owner_id | uuid null | 私人案件的擁有者；空值是事務所共用案件 |
| handoff_note | text null | check：長度 ≤ 500 |
| handoff_by | uuid null | |
| handoff_at | timestamptz null | |
| signed | boolean not null default false | |
| signed_at | timestamptz null | |
| signed_by | uuid null | |
| created_by, updated_by | uuid not null | |
| created_at, updated_at | | |

**同所保證**：`assignee_id`、`appraiser_id`、`private_owner_id`、`handoff_by`、`signed_by`、`created_by`、`updated_by` 各用複合外鍵 `(office_id, X) → members(office_id, id)`。別的事務所的成員 id 在資料庫層就寫不進去。`appraiser_id` 必須是「估價師」身分，這是身分規則，在第 2 段由 Service 檢查。

索引：`ix_cases_office_id_stage`、`ix_cases_office_id_assignee_id`、`ix_cases_office_id_due_date`（清單與看板用）。

成員不能刪除（只能停用），所以這些外鍵用預設的 `NO ACTION`。

### models（估價模型）

| 欄位 | 型別 | 說明 |
|---|---|---|
| id | uuid PK | |
| office_id | uuid not null | |
| model_key | text not null | 案件文件的 `modelId`（例如 `m1`）；`uq_models_office_id_model_key` |
| name | text not null | |
| data | jsonb not null | 模型文件 |
| version | integer not null default 1 | |
| created_by, updated_by | uuid not null | 複合外鍵到 members |
| created_at, updated_at | | |

Python 類別叫 `ValuationModel`，避免和 SQLAlchemy 的「model」混在一起；資料表名稱依 steering 叫 `models`。

### office_settings

每個事務所一列：`office_id` 是主鍵也是外鍵。欄位：`data jsonb not null`、`version integer not null default 1`、`updated_by uuid null`（複合外鍵）、`updated_at`。

### office_comparables（本所案例）

| 欄位 | 型別 | 說明 |
|---|---|---|
| id | uuid PK | |
| office_id | uuid not null | |
| data | jsonb not null | 一筆案例（舊版 `own` 陣列中的一個元素） |
| version | integer not null default 1 | |
| created_by, updated_by | uuid not null | 複合外鍵 |
| created_at, updated_at | | |

### audit_logs

| 欄位 | 型別 | 說明 |
|---|---|---|
| id | bigint identity PK | 依寫入順序遞增，方便歷程排序 |
| office_id | uuid not null | |
| actor_id | uuid null | 執行的成員；系統排程等沒有成員時是空值。複合外鍵 |
| via_ai | boolean not null default false | AI 代表 actor 執行 |
| entity_type | text not null | `case`、`model`、`office_settings`、`office_comparable`、`member`、`office` |
| entity_id | text not null | 用文字存，`office_settings` 這類沒有 uuid 的也能放 |
| action | text not null | 例如 `create`、`update`、`sign`、`delete`、`handoff` |
| changes | jsonb null | 前後值 |
| created_at | timestamptz not null default now() | |

索引：`ix_audit_logs_office_id_entity_type_entity_id`。

**只能新增**：migration 建立觸發器函式 `audit_logs_append_only()`，在 `BEFORE UPDATE OR DELETE` 時丟出錯誤。這是資料庫層的保險；正常路徑是 Repository 根本沒有修改與刪除方法。

> 這和 tech.md「觸發器規則改成 Service 層規則」不衝突：那條指的是業務規則（誰能改什麼）。「稽核紀錄永不改寫」是不分入口的資料完整性，放在資料庫最穩。

### 私人案件

個人版升級成企業版後，舊案件預設是私人的（`private_owner_id` 是升級前那位估價師），只有他看得到；他可以一件一件移進事務所共用空間（`private_owner_id` 改成空值）。新建的案件都是共用的。

「看得到」的條件是：同一事務所，而且（共用，或擁有者是自己）。`CaseRepository` 覆寫 `_select()` 加上這個條件，刪除也一樣；所以私人案件和別所案件一樣，對同事來說是「找不到」。升級與移入的流程在第 2、3 段。

## Actor

```python
@dataclass(frozen=True, slots=True)
class Actor:
    member_id: uuid.UUID
    office_id: uuid.UUID
    role: Role            # StrEnum：appraiser、assistant、manager
    via_ai: bool = False
```

`Role` 也定義在 `actor.py`。

## Repository 基底

```python
class OfficeScopedRepository(Generic[ModelT]):
    model: ClassVar[type[ModelT]]   # 有 office_id 欄位的 model

    def __init__(self, session: AsyncSession, actor: Actor) -> None: ...
    @property
    def office_id(self) -> uuid.UUID: ...
    def _select(self) -> Select[tuple[ModelT]]:   # 已帶 office_id 條件
    async def get(self, entity_id) -> ModelT | None
    async def list(self) -> Sequence[ModelT]
    async def add(self, entity: ModelT) -> ModelT  # 強制把 office_id 設成綁定的事務所；flush，不 commit
```

- 建構子只收 Actor，不收 office_id，所以呼叫端無法傳錯事務所。
- `add()` 如果 entity 已經帶了不同的 `office_id`，丟出 `ValueError`，不默默改掉。
- 子類別新增的查詢一律從 `self._select()` 開始。
- 不提供 `delete()` 基底方法；需要刪除的 Repository（cases、models、office_comparables）自己實作，並以 `office_id` 與 id 雙條件刪除。

各 Repository 第 1 段只做基本的讀寫：

| Repository | 方法 |
|---|---|
| OfficeRepository | `get_current()`：只讀綁定的事務所 |
| MemberRepository | `get`、`list`、`get_by_email`（只在本所內找）、`add` |
| CaseRepository | `get`、`get_by_case_no`、`list`、`add`、`delete`；全部方法另外排除別人的私人案件 |
| ModelRepository | `get`、`get_by_key`、`list`、`add`、`delete` |
| OfficeSettingsRepository | `get_current()`、`add` |
| OfficeComparableRepository | `get`、`list`、`add`、`delete` |
| AuditLogRepository | `add`、`list_for(entity_type, entity_id)`；沒有修改與刪除 |

版本號檢查、身分規則、稽核寫入時機都是第 2 段 Service 的工作。

登入時「用 email 找出是哪個事務所的成員」需要跨事務所查一次。這個查詢屬於第 3 段的登入流程，會在那時加一個不綁事務所、只回傳 Actor 所需欄位的專用函式，並寫明理由。第 1 段不提供。

## 測試

- `tests/fixtures/offices.py`：在測試 transaction 中建立事務所 A、B，各有估價師、助理、經營管理各一位，回傳對應的 Actor。
- `tests/repositories/`：每個 Repository 一個檔案。每個方法有「用 B 的 Actor 讀或刪 A 的資料 → 找不到或刪除 0 筆」的測試。
- 資料庫約束測試：A 的案件把負責人設成 B 的成員 → `IntegrityError`；更新或刪除稽核紀錄 → 資料庫錯誤；`members.email` 重複 → `IntegrityError`。
- 現有 `test_migrations.py` 會自動涵蓋 0002 的升級、降級與再升級。

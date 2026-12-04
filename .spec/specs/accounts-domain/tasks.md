# Tasks Document

## Task Status Markers

| Marker | Meaning | Description |
|------|------|------|
| `[ ]` | To do | Task not yet started |
| `[x]` | Done | Implemented and verified to pass |
| `[~]` | Needs rework | Affected by a design change, needs reimplementation |
| `[-]` | Removed | Removed by a design change, code already cleaned up |

## 執行說明

- 測試需要 compose 中的 postgres：`podman compose up -d postgres`，再從 backend/ 執行 `POSTGRES_HOST=127.0.0.1 uv run pytest`（.env 的變數要先載入）。
- 每個 Phase 完成後跑 `uv run pytest`、`uv run ruff check .`、`uv run mypy src`。

---

## 第 1 段：核心資料表與 Repository 基底

### Phase 1：型別與 model

- [x] 1. Actor 與 Role
  - File: src/appraisal/actor.py
- [x] 2. 7 個 model 與共用欄位
  - File: src/appraisal/models/*.py（見 design「資料表」）
- [x] 3. Alembic revision 0002（含 audit_logs 只能新增的觸發器；downgrade 要能完整移除）
  - File: alembic/versions/0002_core_tables.py

### Phase 2：Repository

- [x] 4. OfficeScopedRepository 基底
  - File: src/appraisal/repositories/base.py
- [x] 5. 7 個 Repository
  - File: src/appraisal/repositories/*_repository.py

### Phase 3：測試

- [x] 6. 兩個事務所的測試 fixture
  - File: tests/fixtures/offices.py、tests/conftest.py
- [x] 7. 每個 Repository 的隔離測試
  - File: tests/repositories/test_*.py
- [x] 8. 資料庫約束測試（跨所負責人、稽核只能新增、email 唯一）
  - File: tests/repositories/test_constraints.py

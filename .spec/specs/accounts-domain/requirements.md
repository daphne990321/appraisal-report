# Requirements：資料模型、帳號與身分（accounts-domain）

## 分段

這個節點很大，分成 4 段，各段在路線圖上有自己的節點（accounts-domain 的子節點）：

| 段 | 節點 | 內容 | 依賴 |
|---|---|---|---|
| 1 | accounts-domain-schema | 核心資料表、Repository 基底（強制事務所條件）、執行者（Actor）型別 | foundation |
| 2 | accounts-domain-rules | 案件、模型、設定的 Service 規則（身分、簽名鎖定、版本、稽核）；建立事務所指令與內建模型 | 第 1 段 |
| 3 | accounts-domain-login | 本系統帳號登入、session、自行註冊、邀請、重設密碼、停用成員 | 第 2 段 |
| 4 | accounts-domain-providers | 外部登入提供者（Google、Microsoft、Meta）與提供者介面 | 第 3 段 |

本文件目前只寫第 1 段。後面各段開工時再補。

---

## 第 1 段：核心資料表與 Repository 基底

### 背景

新版不使用資料庫的 row-level security。事務所隔離改在 Repository 與 Service 層做（steering tech.md「多事務所隔離」）。所以 Repository 的形狀本身就要讓「忘了帶事務所條件」寫不出來。

### R1 核心資料表

1. 系統 SHALL 有以下資料表，全部由 Alembic migration 建立：`offices`、`members`、`cases`、`models`、`office_settings`、`office_comparables`、`audit_logs`。
2. 登入相關的資料表（`identities`、`invitations`、`sessions`、`password_resets`）SHALL 留到第 3 段，和使用它們的程式一起加入。
3. 時間欄位 SHALL 一律是 `timestamptz`。
4. 名稱 SHALL 符合 structure.md 的命名規則與 `NAMING_CONVENTION`。

### R2 事務所隔離由資料表結構保證

1. 除了 `offices`，每張表 SHALL 有 `office_id` 欄位，不能是空值。
2. 案件的負責人、估價師、交接留言人、簽名人，以及模型、設定、本所案例的建立人與修改人，SHALL 只能是同一事務所的成員；這由資料庫的複合外鍵保證，不只靠程式。
3. 稽核紀錄 SHALL 只能新增；資料庫 SHALL 拒絕修改與刪除。

### R3 Repository 基底

1. 每個 Repository SHALL 在建立時綁定一個事務所，之後所有查詢與寫入都自動帶上這個事務所條件。
2. SHALL 沒有「不帶事務所」的查詢方法（`offices` 的 Repository 也只能讀自己綁定的那一個事務所）。
3. 用別的事務所的資料 id 讀取 SHALL 得到「找不到」，和資料不存在一樣，不透露資料存在。
4. 私人案件（個人版升級後還沒移入共用空間的舊案件）SHALL 只有擁有者讀得到、刪得到；對同事和別的事務所一樣是「找不到」。
5. Repository SHALL 不 commit。

### R4 執行者（Actor）

1. SHALL 有一個不可變的 Actor 型別：成員 id、事務所 id、身分、是否為 AI 代為執行。
2. Repository 綁定事務所時 SHALL 從 Actor 取得事務所 id，避免呼叫端各自傳 id。

### R5 測試

1. 每個 Repository 的每個公開方法 SHALL 至少有一個「別的事務所」的拒絕測試。
2. SHALL 有測試證明：負責人不能是別的事務所的成員（資料庫拒絕）；稽核紀錄不能修改或刪除。
3. Alembic 升級、降級、再升級 SHALL 可以重複執行（現有 test_migrations 涵蓋）。

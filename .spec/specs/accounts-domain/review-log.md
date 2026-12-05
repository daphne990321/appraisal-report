# Review Log：accounts-domain

## 第 1 段：建構師自行決定的事項（briefing 時逐項請使用者確認是否推翻）

| # | 決定 | 理由 | 替代方案 |
|---|---|---|---|
| D1 | 主鍵用 uuid（`gen_random_uuid()`），稽核紀錄用遞增 bigint | 和舊版 Supabase 相同，搬資料時 id 不用換；稽核紀錄要依寫入順序排序 | 全部用遞增整數（網址上的 id 可被猜測） |
| D2 | 「同一事務所」用複合外鍵 `(office_id, X) → members(office_id, id)` 在資料庫層保證 | 隔離是產品的第一條原則，資料庫層多一道保險；成本只是 members 多一個唯一約束 | 只靠 Service 檢查 |
| D3 | 稽核紀錄只能新增，由資料庫觸發器強制 | 不分入口的資料完整性；tech.md 說「觸發器改 Service」指的是業務規則 | 只靠 Repository 不提供修改方法 |
| D4 | `members.email` 全站唯一並存小寫 | 一人一所（q-multi-office-person 決定 A）；大小寫不同視為同一個 email | 每個事務所內唯一 |
| D5 | Repository 建構子只收 Actor，不收 office_id | 呼叫端沒有機會傳錯事務所 | 收 office_id（較彈性但容易傳錯） |
| D6 | `actor.py` 放在套件根目錄 | api、services、repositories 都會用；放在任何一層都會讓別層反向依賴 | 放在 services/ |
| D7 | 登入時跨事務所找成員的查詢，留到第 3 段才加，並且是唯一的例外 | 第 1 段沒有使用者；例外越晚加、越少、越明確越好 | 現在就在 MemberRepository 加一個不綁事務所的方法 |
| D8 | 登入相關資料表（identities、invitations、sessions、password_resets）移到第 3 段 | 資料表和使用它的程式一起加入、一起測試 | 第 1 段一次建好全部資料表 |

## 2026-12-05 使用者決定後的修改

| # | 修改 | 來源 |
|---|---|---|
| C1 | 移除 `members.license_verified_at` | 使用者決定不核對估價師身分（系統是輔助工具） |
| C2 | `cases` 加 `private_owner_id`；CaseRepository 排除別人的私人案件 | 使用者決定個人版升級後，舊案件逐件選擇是否移入共用空間，沒移入的只有自己看得到 |

migration 0002 還沒部署到任何正式環境，所以直接修改 0002，不另加 revision。

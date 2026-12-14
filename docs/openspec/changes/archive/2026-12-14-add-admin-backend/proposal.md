# Proposal

## Why

目前「澳門校園活動助手」只有前台用戶端（活動列表／搜索／詳情），活動數據只能靠種子數據寫死，學校管理員無法自行維護活動內容。Issue#1（Stage 1）要求新增後台管理系統，讓管理員登錄後管理活動生命週期，並按學校劃分管理權限。

## What Changes

- 新增管理員後台入口（`/admin`）與登錄頁；未登錄訪問後台一律跳轉登錄頁。
- 新增管理員登錄／登出與會話身份驗證；密碼雜湊存儲，不明文落庫。
- 新增活動管理功能：創建、編輯、刪除、發布、取消發布、設置狀態；狀態集合為四態 `draft`（草稿）／`published`（已發布）／`cancelled`（已取消）／`ended`（已結束）。
- 新增後台活動列表管理頁，含五欄：活動名稱、舉辦學校、活動時間、當前狀態、創建時間（`activities` 表新增 `created_at` 欄位）。
- 新增兩級權限：超級管理員（super）管理所有活動與管理員賬號（創建／啟用停用／重置密碼／指派學校）；普通管理員（normal）只能管理自己負責學校的活動，越權操作返回 403。
- 初始化時種入默認管理員賬號（1 個 super＋每校 1 個 normal），預設憑證寫入 README 並提示上線前修改。
- 前台可見性規則不變：僅 `published` 活動對前台可見；取消發布／取消／結束後前台即時隱藏。
- 項目結構重構：前台用戶端與後台管理端代碼分離（Flask Blueprint 分包，前台路由行為保持不變）。
- 更新 README：後台入口、默認賬號、權限說明、新目錄結構、運行與測試方式。
- 交付範圍含 CI 更新與 Render staging 部署連接（staging 實際部署需用戶提供 Render 賬號／服務授權，於交付階段執行）。

## Capabilities

### New Capabilities

- `admin-auth`: 管理員登錄、登出、會話身份驗證與後台入口保護（未登錄跳轉、錯誤憑證提示、登出失效）。
- `admin-authorization`: 兩級角色權限（super／normal）、normal 限本校活動的越權攔截（403）、super 對管理員賬號的管理。
- `activity-management`: 後台活動 CRUD、四態狀態流轉（發布／取消發布／設置狀態）、五欄列表頁，以及狀態變化對前台可見性的聯動。

### Modified Capabilities

（無——現有 specs 為空，前台既有行為不變，其可見性規則由 `activity-management` 的聯動場景覆蓋。）

## Impact

- **代碼**：`app.py`／`models.py` 重構為前後台分離的包結構（Blueprint）；新增管理員模型與鑑權模組；`templates/`、`static/` 按前台／後台分區。
- **數據**：SQLite `activities` 表新增 `created_at`；新增 `admins` 表（賬號、密碼雜湊、角色、負責學校、啟用狀態）；既有種子活動補 `created_at`，存量數據兼容（`ALTER TABLE` 加欄，不引入遷移框架）。
- **依賴**：使用 Flask 內建 session 與 Werkzeug 密碼雜湊，不新增第三方依賴。
- **測試／CI**：新增後台鑑權、權限、CRUD／狀態、列表頁測試；既有 4 個前台測試保持綠；CI 沿用 pytest。
- **文檔／部署**：README 更新；Render staging 部署連接（交付階段需用戶授權）。
- **不在範圍**：Issue#2 收藏缺陷修復；前台搜索／篩選／詳情行為變更；數據庫遷移框架。
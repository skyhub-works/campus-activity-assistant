---
comet_change: add-admin-backend
role: technical-design
canonical_spec: openspec
archived-with: 2026-12-14-add-admin-backend
status: final
---

# Design

## Context

見 proposal.md－Why。現狀約束：單體 Flask（`app.py` 兩條前台路由）＋ `models.py`（SQLite、模塊級 `DB` 路徑、`init_db()` 冪等種入）；4 個 pytest 基線通過 `import app`／`import models` 與 monkeypatch `models.DB` 隔離臨時庫；無第三方鑑權依賴；CI 已跑 pytest。

## Goals / Non-Goals

**Goals:**
- 前後台代碼物理分離（Blueprint 分包），前台路由與模板行為不變。
- 後台鑑權、兩級權限、活動生命週期管理可被 pytest 場景化驗證。
- 存量 `data.db` 原地兼容升級（加欄＋加表），不丟數據。

**Non-Goals:**
- 不引入 Flask-Login／JWT／數據庫遷移框架／前後端分離 SPA。
- 不做註冊、找回密碼、審計日誌、分頁搜索等超出 Issue#1 的後台能力。

## Decisions

### D1 包結構：`campus/` 應用包＋雙 Blueprint
```
app.py                    # 薄入口：app = create_app()；python app.py 啟動方式不變
campus/
  __init__.py             # create_app()：secret key、註冊 front/admin Blueprint、init_db()
  db.py                   # 連接、schema 初始化、冪等加欄遷移
  models.py               # 活動數據訪問（含 created_at、狀態常量、後台查詢）
  admins.py               # 管理員賬號數據訪問＋密碼雜湊
  auth.py                 # login_required / super_required 裝飾器、當前管理員加載
  front/                  # 前台 Blueprint：routes.py＋templates/（index/detail）
  admin/                  # 後台 Blueprint（url_prefix=/admin）：routes.py＋templates/
static/                   # css/js 共享；static/admin/ 放後台資源
tests/                    # 既有前台測試適配新 import；新增 auth/權限/活動管理測試
```
- 理由：Blueprint 是 Flask 原生模塊化手段，單進程單庫即可分離前後台；比雙 Flask 應用省去跨應用共享 DB/session 的複雜度。
- 備選：雙獨立應用（部署複雜、共享庫併發寫）、僅目錄分文件不分包（分離不徹底）。
- 兼容：頂層 `models.py` 移除，測試改為 patch `campus.models.DB`（或 `campus.db.DB`，以實作為準）；`app.py` 仍暴露 `app`，前台斷言不變。

### D2 鑑權：Flask 簽名 session＋Werkzeug 密碼雜湊
- `werkzeug.security.generate_password_hash / check_password_hash`（scrypt/pbkdf2），密碼不明文落庫。
- 登錄成功 `session.clear()` 後寫入 `admin_id`（防會話固定）；每個後台請求按 `admin_id` 從 DB 重載賬號並校驗 `is_active`，保證「停用即時生效」。
- `SECRET_KEY` 讀環境變量，開發缺省值僅限本地；staging 必須配置。
- 備選：Flask-Login（新增依賴，收益小）、JWT（服務端渲染表單場景無收益）。

### D3 權限：裝飾器＋資源歸屬檢查
- `@login_required`：未登錄頁面請求 302 至 `/admin/login`，非 GET 操作請求返回 401。
- `@super_required`：賬號管理路由專用，normal 返回 403。
- 活動路由統一經 `can_manage(admin, activity)`：super 放行；normal 僅本校，否則 403。創建時 normal 的 school 強制為本校（提交他校 → 403）。
- 列表查詢按角色過濾：super 全量、normal `WHERE school=?`。

### D4 狀態模型：四態＋顯式動作
- 合法狀態常量 `draft / published / cancelled / ended`；創建默認 `draft`。
- 專用動作路由：發布（draft→published）、取消發布（published→draft）；通用設置狀態路由接受四態之一，非法值 400。
- 前台查詢沿用 `WHERE status='published'`，可見性聯動天然成立。

### D5 數據遷移：冪等加欄＋新表
- `PRAGMA table_info(activities)` 檢測無 `created_at` 時 `ALTER TABLE ... ADD COLUMN created_at TEXT`，存量行回填初始化時刻；新行寫入當前時間（`YYYY-MM-DD HH:MM:SS`）。
- 新表 `admins(id, username UNIQUE, password_hash, role, school, is_active, created_at)`；表空時種入 1 super（`admin`）＋4 normal（每校一個），預設密碼 `admin123`，README 明示上線前修改。
- 備選：重建表搬數據（風險高）、遷移框架（超出規模）。

### D6 測試與 CI
- 沿用 tmp_path＋monkeypatch DB 隔離；新增登錄 helper fixture；覆蓋三份 delta spec 的全部場景（含越權 403、停用即時生效、前台聯動、五欄列表）。
- CI 沿用現有 pytest 工作流，必要時補環境變量；staging 部署於交付階段執行（需用戶 Render 授權）。

## Risks / Trade-offs

- [預設弱憑證被帶上線] → README 顯著警告＋staging 部署前提示修改；種入僅在表空時發生，不覆蓋已改密碼。
- [表單 POST 無 CSRF token] → 依賴 Flask session cookie 默認 SameSite=Lax 緩解；列為已知限制，不在本次擴大範圍。
- [重構破壞前台基線] → 先跑綠基線再重構，前台 4 測試僅改 import 不改斷言，重構後立即復跑。
- [SQLite 併發寫鎖] → 演示規模可接受；連接按請求短生命周期，沿用現狀。
- [staging 需外部賬號] → 交付階段前向用戶索取 Render 授權，代碼側先保證可部署（入口/依賴/啟動命令不變）。

## Migration Plan

1. 合入後首次啟動自動完成加欄與建表（冪等，可重複執行）。
2. 回滾：代碼回退即可；`created_at` 欄與 `admins` 表對舊代碼無害（舊查詢不引用），無需回滾數據。
3. staging：Render 以 `python app.py` 等價命令啟動，配置 `SECRET_KEY`；部署與驗證於交付階段執行。

## 細化設計（已經用戶批准，與 D1–D6 一致）

### R1 路由表
前台（front Blueprint，行為不變）：`GET /`、`GET /activity/<id>`。
後台（admin Blueprint，url_prefix=`/admin`）：
- `GET /admin` → 302 `/admin/activities`（未登錄被 login_required 攔截至登錄頁）
- `GET/POST /admin/login`、`POST /admin/logout`
- `GET /admin/activities` 五欄列表（角色過濾）
- `GET/POST /admin/activities/new`、`GET/POST /admin/activities/<id>/edit`
- `POST /admin/activities/<id>/delete`（頁面 confirm() 確認後提交）
- `POST /admin/activities/<id>/publish`、`POST /admin/activities/<id>/unpublish`
- `POST /admin/activities/<id>/status`（表單帶 status 欄位，四態校驗，非法 400）
- `GET /admin/admins`、`POST /admin/admins/new`、`POST /admin/admins/<id>/toggle`、`POST /admin/admins/<id>/reset-password`、`POST /admin/admins/<id>/school`（均 super_required）

### R2 模塊職責與 DB 單一來源
- `campus/db.py`：唯一 `DB` 路徑常量＋`_conn()`＋`init_db()`（建表、PRAGMA 檢測加欄、回填、種子）。
- `campus/models.py`：活動數據訪問；`campus/admins.py`：賬號訪問＋雜湊。二者經 `db._conn()` 取連接，測試 monkeypatch `campus.db.DB` 一處即可隔離。
- `campus/auth.py`：`current_admin()`（按 session.admin_id 每請求重載＋is_active 校驗，存 `g`）、`login_required`（GET 302 登錄頁；非 GET 401）、`super_required`（normal 403）、`can_manage(admin, activity)`。
- 頂層 `models.py` 移除；`app.py` 薄入口 `app = create_app()`；`create_app` 內 `SECRET_KEY = os.environ.get("SECRET_KEY", <開發缺省值>)`、註冊雙 Blueprint、`init_db()`。

### R3 會話與登錄流程
- 登錄成功：`session.clear()` → `session["admin_id"]`；失敗 flash 錯誤（不區分賬號不存在/密碼錯，停用賬號提示「賬號已停用」）。
- 每請求重載賬號：停用/刪除即時生效（已登錄會話後續請求被拒絕）。
- 登出：`session.clear()` → 302 登錄頁。

### R4 數據與遷移細節
- `activities.created_at TEXT`；PRAGMA table_info 缺欄時 ALTER＋以當前時間回填存量；新行寫 `YYYY-MM-DD HH:MM:SS`。
- `admins(id INTEGER PK, username TEXT UNIQUE, password_hash TEXT, role TEXT CHECK(role IN ('super','normal')), school TEXT, is_active INTEGER DEFAULT 1, created_at TEXT)`；normal 必有 school，super school 為 NULL。
- 種子：`admin`（super）＋`um_admin/mpu_admin/utm_admin/cityu_admin`（normal，對應四校），werkzeug `generate_password_hash`（默認 scrypt）。僅表空時種入。
- 活動創建：必填 title/school/date/category；其餘欄位沿用現有 17 欄可選默認；寫 created_at、status=draft。

### R5 模板與靜態資源
- `campus/front/templates/`（index/detail 原樣遷移）、`campus/admin/templates/`（base_admin.html＋login/activities/activity_form/admins）。
- 後台沿用 Tailwind CDN＋Noto Sans TC 風格；`static/admin/admin.css` 少量補充；前台 `/static/...` 絕對路徑引用不變。
- 刪除確認用原生 `confirm()`；操作結果用 flash 提示。

### R6 測試與 CI
- `tests/conftest.py`：autouse fixture patch `campus.db.DB`→tmp_path；`client`；`login(username,password)` helper；`super_client`/`normal_client` fixture。
- 既有 `tests/test_app.py` 僅改 import/patch 點，斷言不變；新增 `test_db_migration.py`、`test_admin_auth.py`、`test_admin_permissions.py`、`test_activity_management.py` 覆蓋三份 spec 全部場景。
- CI 已跑 `python -m pytest -q`（Python 3.11），無需改動即可跑新測試；staging job 已存在（main＋STAGING_DEPLOY_HOOK），交付階段配置 hook/Render 服務。

### 失敗路徑
- 遷移失敗：init_db 在事務內執行，失敗即拋錯不留半遷移態；測試覆蓋舊庫升級。
- 越權繞過：所有活動寫路由統一先 `can_manage`；列表 SQL 級過濾；測試含直接構造他校 id 的請求。
- 會話固定/停用滯後：登錄 clear session；每請求重載賬號。

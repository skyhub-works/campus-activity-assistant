# Brainstorm Summary — add-admin-backend

狀態：候選方案（待 Design Wait 用戶確認）。來源：Open 已批准的 proposal.md、三份 delta specs、design.md D1–D6；本摘要只做技術細化，不改變已批准範圍，無 Spec Patch。

## 已確認事實（Open 階段批准）

- 四態狀態 draft/published/cancelled/ended；前台僅 published 可見。
- super/normal 兩級權限；normal 越權 403；super 管賬號。
- 前後台 Blueprint 分包；存量 data.db 冪等升級；預設賬號 1 super＋4 normal（admin123）。
- 交付含 CI 與 Render staging（部署於交付階段，需用戶 Render 授權）。

## 細化決策（候選）

### R1 路由表
前台（front Blueprint，行為不變）：`GET /`、`GET /activity/<id>`。
後台（admin Blueprint，url_prefix=`/admin`）：
- `GET /admin` → 302 `/admin/activities`（未登錄則被 login_required 攔截至登錄頁）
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
- 頂層 `models.py` 移除；`app.py` 薄入口 `app = create_app()`；`create_app` 內 `SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-...")`、註冊雙 Blueprint、`init_db()`。

### R3 會話與登錄流程
- 登錄成功：`session.clear()` → `session["admin_id"]`；失敗 flash 錯誤（不區分賬號不存在/密碼錯，停用賬號提示「賬號已停用」）。
- 每請求重載賬號：停用/刪除即時生效（已登錄會話後續請求 401/302）。
- 登出：`session.clear()` → 302 登錄頁。

### R4 數據與遷移細節
- `activities.created_at TEXT`；PRAGMA table_info 缺欄時 ALTER＋以當前時間回填存量；新行寫 `YYYY-MM-DD HH:MM:SS`。
- `admins(id INTEGER PK, username TEXT UNIQUE, password_hash TEXT, role TEXT CHECK(role IN ('super','normal')), school TEXT, is_active INTEGER DEFAULT 1, created_at TEXT)`；normal 必有 school，super school 為 NULL。
- 種子：`admin`（super）＋`um_admin/mpu_admin/utm_admin/cityu_admin`（normal，對應四校），werkzeug `generate_password_hash`（默認 scrypt）。僅表空時種入。
- 活動創建行爲：必填 title/school/date/category；其餘欄位沿用現有 17 欄可選默認；創建行爲寫 created_at、status=draft。

### R5 模板與靜態資源
- `campus/front/templates/`（index/detail 原樣遷移）、`campus/admin/templates/`（base_admin.html＋login/activities/activity_form/admins）。
- 後台沿用 Tailwind CDN＋Noto Sans TC 風格；`static/admin/admin.css` 少量補充；前台 `/static/...` 絕對路徑引用不變。
- 刪除確認用原生 `confirm()`；操作結果用 flash 提示。

### R6 測試與 CI
- `tests/conftest.py`：autouse fixture patch `campus.db.DB`→tmp_path；`client`；`login(username,password)` helper；`super_client`/`normal_client` fixture。
- 既有 `tests/test_app.py` 僅改 import/patch 點，斷言不變；新增 `test_db_migration.py`、`test_admin_auth.py`、`test_admin_permissions.py`、`test_activity_management.py` 覆蓋三份 spec 全部場景。
- CI 已跑 `python -m pytest -q`（Python 3.11），無需改動即可跑新測試；staging job 已存在（main＋STAGING_DEPLOY_HOOK），交付階段配置 hook/Render 服務。

## 風險與失敗路徑

- 遷移失敗（ALTER 異常）：init_db 在事務內執行，失敗即拋錯不留半遷移態；測試覆蓋舊庫升級。
- 越權繞過：所有活動寫路由統一先 `can_manage`；列表 SQL 級過濾；測試含直接構造他校 id 的請求。
- 會話固定/停用滯後：登錄 clear session；每請求重載賬號。
- 預設弱憑證：README 警告；staging 部署前提示修改（交付階段執行）。
- CSRF：沿用 SameSite=Lax 緩解，列已知限制（Open 已批准設計如此）。

## 結論

單一合理方案（Open 已定架構），本輪僅細化路由/模塊/遷移/測試細節，無新增取捨需用戶裁決；提交 Design Wait 統一確認。
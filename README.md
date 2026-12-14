# 澳門校園活動助手（Campus Activity Hub）

面向澳門高校學生的校園活動信息平台・脫敏演示數據。前台供學生瀏覽活動，後台供學校管理員管理活動內容。

## 功能
### 前台（用戶端）
- 活動列表（卡片式、現代UI、響應式 Web），僅顯示已發布（published）活動。
- 關鍵詞搜索（標題/描述）、學校／類型篩選、活動詳情頁。
- 收藏（**已知缺陷 BUG-01：僅存內存、刷新後丟失**，見 Issue#2）。

### 後台（管理端，`/admin`）
- 管理員登錄／登出（Flask 簽名 session，密碼 Werkzeug scrypt 雜湊存儲）。
- 活動管理：創建／編輯／刪除（頁面確認）／發布／取消發布／設置狀態。
- 活動四態：`draft` 草稿（創建默認）→ `published` 已發布（前台可見）；`cancelled` 已取消、`ended` 已結束（前台隱藏）。
- 後台活動列表五欄：活動名稱／舉辦學校／活動時間／當前狀態／創建時間。
- 兩級權限：
  - **超級管理員（super）**：管理所有學校的活動＋管理員賬號（創建／啟用停用／重置密碼／指派學校）。
  - **普通管理員（normal）**：僅能查看與管理自己負責學校的活動，越權操作返回 403。
- 停用賬號即時生效：已登錄會話的後續請求立即被拒絕。

## 後台入口與預設賬號
入口：`http://127.0.0.1:5001/admin`（未登錄自動跳轉登錄頁）。

| 賬號 | 角色 | 負責學校 | 預設密碼 |
|------|------|----------|----------|
| `admin` | 超級管理員 | 全部 | `admin123` |
| `um_admin` | 普通管理員 | 澳門大學 | `admin123` |
| `mpu_admin` | 普通管理員 | 澳門理工大學 | `admin123` |
| `utm_admin` | 普通管理員 | 澳門旅遊大學 | `admin123` |
| `cityu_admin` | 普通管理員 | 澳門城市大學 | `admin123` |

> **⚠️ 安全警告：預設密碼僅供本地演示，上線（含 staging）前必須通過後台「賬號管理→重置密碼」全部修改，並配置環境變量 `SECRET_KEY`（開發缺省值不可用於生產）。**

種子僅在管理員表為空時種入，不會覆蓋已修改的密碼。存量 `data.db` 首次啟動自動冪等升級（活動表加 `created_at` 欄並回填、新建 `admins` 表），不丟數據。

## 技術棧
Flask＋SQLite＋Jinja2＋Tailwind(CDN)＋原生 JS；pytest；GitHub Actions CI；Render staging。

## 目錄（前後台分離）
```
app.py                  # 薄入口：app = create_app()
campus/
  __init__.py           # create_app：SECRET_KEY＋註冊雙 Blueprint＋init_db
  db.py                 # 唯一 DB 路徑＋schema 初始化＋冪等遷移＋種子
  models.py             # 活動數據訪問（前台查詢＋後台 CRUD/狀態）
  admins.py             # 管理員賬號訪問＋密碼雜湊
  auth.py               # login_required / super_required / can_manage
  front/                # 前台 Blueprint：routes.py＋templates/（index/detail）
  admin/                # 後台 Blueprint（/admin）：routes.py＋templates/
static/                 # css/js/img 共享；static/admin/ 後台樣式
tests/                  # 前台基線＋遷移＋鑑權＋權限＋活動管理測試
.github/workflows/ci.yml
docs/                   # architecture＋issues＋openspec 變更記錄
```

## 本地運行
```
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q     # 全量測試（前台基線＋後台場景）
python app.py           # http://127.0.0.1:5001（後台 /admin）
```
可選環境變量：`SECRET_KEY`（會話簽名密鑰；本地未配置時使用開發缺省值）。

## 已知問題／任務
- Issue#1：後台管理（本次已實現，見 `docs/openspec/changes/add-admin-backend/`）。
- Issue#2：收藏刷新丟失（hotfix，未在本次範圍）。
- 已知限制：後台表單未加 CSRF token（依賴 session cookie SameSite=Lax 緩解）；Tailwind 走 CDN。

## 分支
main＝基線；feature/admin-backend＝後台改造，push→PR→merge→CI/CD。

## Staging
https://campus-activity-assistant-staging.onrender.com
- main 分支 CI 通過後經 `STAGING_DEPLOY_HOOK`（GitHub secret）觸發 Render 部署。
- Render 服務需配置環境變量 `SECRET_KEY`；部署後請立即修改全部預設密碼。
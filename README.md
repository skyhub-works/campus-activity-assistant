# 澳門校園活動助手（Campus Activity Hub）

面向澳門高校學生的校園活動信息平台・TTT A 赛道從頭構建基線（Stage 0）。脫敏演示數據。

## 現有功能（用戶端）
- 活動列表（卡片式、現代UI、響應式 Web）。
- 關鍵詞搜索（標題/描述）。
- 學校／類型篩選。
- 活動詳情頁。
- 收藏（**已知缺陷 BUG-01：僅存內存、刷新後丟失**，見 Issue#2）。
- **後台管理尚未建設**＝Stage 1 需求（Issue#1）。

## 技術棧
Flask＋SQLite＋Jinja2＋Tailwind(CDN)＋原生 JS；pytest；GitHub Actions CI；Render staging（待接）。

## 目錄
```
app.py            # 路由 / 與 /activity/<id>
models.py         # schema＋seed＋query/get
templates/        # index.html / detail.html
static/js/app.js  # 收藏（內存・缺陷）
tests/test_app.py # 綠基線
.github/workflows/ci.yml
docs/             # architecture＋issues
```

## 本地運行
```
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q     # 4 passed
python app.py           # http://127.0.0.1:5001
```

## 已知問題／任務
- Issue#1：新增後台管理（Stage 1 Comet 需求）。
- Issue#2：收藏刷新丟失（hotfix）。

## 分支
main＝基線；Stage 1 開 feature branch 跑 Comet，push→PR→merge→CI/CD。
## Staging
https://campus-activity-assistant-staging.onrender.com

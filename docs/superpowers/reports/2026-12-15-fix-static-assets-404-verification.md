# 驗證報告：fix-static-assets-404（Issue#4 / BUG-02）

- 日期：2026-12-15
- 流程：Comet Classic hotfix（SDK Run，direct 實施＋用戶指定 TDD）
- 工作區：current（fix/static-assets-404 分支，基線 main e8a87e9）
- 結論：**PASS**

## 問題與根因

包結構重構（add-admin-backend）合併上線後，staging 全部靜態資源 404。根因：`campus/__init__.py` `create_app()` 用 `Flask(__name__)`，`root_path` 為 `campus/`，缺省 `static_folder` 指向不存在的 `campus/static`，頂層 `static/` 未被服務。RED 階段測試實證：3 資源 404，`app.static_folder` 實際值 `...\campus-activity-assistant\campus\static`。

## 修復

`create_app()` 顯式 `static_folder`（`__file__` 推導項目根絕對路徑）＋`static_url_path="/static"`；單處構造參數改動（+9/−1），模板 `/static/...` 引用零改動。

## 驗收核對（proposal 4 項）

| # | 驗收項 | 結果 | 證據 |
|---|---|---|---|
| 1 | 回歸先紅後綠（3×200＋1×404） | ✅ | RED：4 failed, 1 passed（3 資源 404＋static_folder 根因斷言失敗）；GREEN：5 條全過 |
| 2 | 全量綠、原 57 條不破壞 | ✅ | `python -m pytest -q`：62 passed in 35.29s（57 既有＋5 新增） |
| 3 | 根因消除 | ✅ | 實測 `app.static_folder=D:\my_code\Qoder\Lesson_demo\campus-activity-assistant\static`（項目根，目錄存在）；test_static_folder_points_to_project_root 常駐回歸 |
| 4 | commit 含 Fixes #4 | ⏳ | 歸檔提交階段執行（用戶授權 local 交付，提交後停下匯報） |

## 規格驗證

- delta spec `static-assets`：1 需求 3 場景全部有測試映射（圖片→test_static_image_served；CSS/JS→test_static_css_served/test_static_js_served；不存在→test_static_missing_returns_404）
- `openspec validate fix-static-assets-404`：valid
- tasks.md：3/3 完成

## 審查結論

review_mode=off（hotfix 預設）：跳過獨立最終集成審查。依據：單處構造參數修復、無新邏輯/接口/數據變更、低風險；真實 TDD RED/GREEN＋全量回歸＋根因消除實測已覆蓋驗收。改動範圍經 git diff 核對僅 `campus/__init__.py` 與新測試文件，未觸碰 Issue#2 收藏邏輯。

## 已接受偏差／已知限制

1. GREEN 過程中一次全量失敗（1 failed, 61 passed）為**測試期望路徑推導筆誤**（app.py 位於項目根只需一層 dirname，誤寫兩層）；修正測試斷言後全綠，實現代碼未變。如實記錄，不屬實現缺陷。
2. staging 實際部署效果需用戶合併修復分支後由 CI 觸發驗證（本次交付止於本地 commit，push/PR/merge 由用戶指導）。
3. SECRET_KEY 開發缺省值與預設密碼 admin123 之生產警告沿用 add-admin-backend 驗證報告，不在本 hotfix 範圍。

## 檢查結果

<!-- comet-check-results -->

| 检查 | 结果 | 说明 |
| --- | --- | --- |
| TDD RED 復現：python -m pytest tests/test_static_assets.py -q（.venv，項目根） | passed | 修復前 4 failed, 1 passed：hero.jpg/site.css/app.js 均 404；static_folder 斷言實證指向 campus\\static（根因） |
| 全量回歸：python -m pytest -q（.venv，項目根，CI 同款） | passed | 62 passed in 35.29s＝原 57 條全保留＋5 條新靜態回歸；中途 1 failed 為測試期望 dirname 層數筆誤，修正測試後全綠（實現未變），如實記錄於報告偏差 1 |
| 規格驗證：comet classic openspec -- validate fix-static-assets-404 | passed | valid；static-assets delta 1 需求 3 場景全映射至 tests/test_static_assets.py；tasks 3/3 |
| 根因消除＋範圍核對：python -c 實測 static_folder＋git diff --stat | passed | app.static_folder=項目根 static（存在）；改動僅 campus/__init__.py（+9/-1）＋新測試；未觸碰 Issue#2 收藏/路由/權限/數據層/模板 |
| 獨立最終集成審查 | not-run | review_mode=off（hotfix 預設）：單處構造參數低風險修復，真實 TDD＋全量回歸＋根因實測已覆蓋驗收；跳過依據記錄於報告審查結論節 |

<!-- /comet-check-results -->
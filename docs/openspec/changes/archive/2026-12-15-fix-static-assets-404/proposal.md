# Proposal: fix-static-assets-404

## 問題（Issue#4 / BUG-02）

add-admin-backend 重構合併上線後，staging 環境全部靜態資源 404：前台頁面圖片（`/static/img/*.jpg`）、樣式（`/static/css/site.css`）與腳本（`/static/js/app.js`）缺失，頁面視覺與交互退化。本地 `python app.py` 同樣可復現。

## 根因

`campus/__init__.py` 的 `create_app()` 使用 `Flask(__name__)`。`__name__` 為 `campus` 包，Flask 的 `root_path` 解析到 `campus/` 目錄，`static_folder` 缺省指向 **`campus/static`（不存在）**；項目根的頂層 `static/` 不再被服務。重構前單文件 `app.py` 位於項目根，`Flask(__name__)` 缺省即正確，遷入包後此隱式約定失效。

## 修復目標

- `create_app()` 顯式聲明 `static_folder` 指向項目根 `static/`，`static_url_path="/static"`。
- 模板中全部 `/static/...` 引用保持不變；前台與後台頁面靜態資源恢復 200。
- 最小改動：只改 `campus/__init__.py` 一處構造參數，不重構其他代碼。

## 範圍

- 涉及：`campus/__init__.py`（實現）、新增靜態資源回歸測試。
- 不涉及：收藏缺陷 Issue#2（獨立 change）、任何路由/權限/數據層邏輯、模板內容、CI 配置。

## 驗收

1. 回歸測試（先紅後綠）：`/static/img/hero.jpg`、`/static/css/site.css`、`/static/js/app.js` 均返回 200。
2. `python -m pytest -q` 全綠：原 57 條不得破壞，新增回歸通過。
3. 根因消除：`app.static_folder` 指向項目根 `static/` 且目錄存在。
4. commit message 關聯 Issue#4（含 `Fixes #4`）。
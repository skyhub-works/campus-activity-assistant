# Tasks: fix-static-assets-404

## 1. 靜態資源 404 根因修復（Issue#4）

- [x] 1.1 新增 `tests/test_static_assets.py` 回歸測試：`/static/img/hero.jpg`（200 且響應體非空）、`/static/css/site.css`（200）、`/static/js/app.js`（200）、`/static/img/not-exist.jpg`（404）；先運行確認 RED（3 條 200 斷言失敗於 404） <!-- comet-task:5d19bc00-6a73-4c64-961a-287ae697e526 -->
- [x] 1.2 修復 `campus/__init__.py` `create_app()`：顯式 `static_folder` 指向項目根 `static/`（`__file__` 推導絕對路徑）＋`static_url_path="/static"`；回歸轉綠，`python -m pytest -q` 全量綠（原 57 條不破壞） <!-- comet-task:2dbbb77b-f545-491f-9e4c-101d2b434fae -->
- [x] 1.3 根因消除檢查：`create_app().static_folder` 指向項目根 `static/` 且目錄存在；確認改動僅 `campus/__init__.py` 與新測試文件，未觸碰 Issue#2 收藏邏輯 <!-- comet-task:f3d9b722-e4ba-4873-8be1-7dd02bab80b5 -->
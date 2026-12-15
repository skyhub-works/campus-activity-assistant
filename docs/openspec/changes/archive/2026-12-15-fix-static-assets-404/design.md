# Design: fix-static-assets-404（hotfix 簡短設計）

## 根因確認

`Flask(__name__)` 中 `__name__ == "campus"`，Flask 以包的 `root_path`（`<項目根>/campus`）解析缺省 `static_folder="static"` → `<項目根>/campus/static`（不存在）。頂層 `static/` 自包結構重構後不再被服務；模板 `/static/...` 引用全部 404。

## 修復方案（選定）

`create_app()` 構造參數顯式化，單行改動：

```python
app = Flask(
    __name__,
    static_folder=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static"),
    static_url_path="/static",
)
```

- 以 `__file__` 推導項目根絕對路徑，與進程 cwd 無關；`os` 已 import，無新依賴。
- `static_url_path="/static"` 顯式固定 URL 前綴，模板引用零改動。
- 不改 Blueprint、路由、模板、數據層；不觸碰 Issue#2 收藏邏輯。

## 備選與取捨

- `static_folder="../static"`（相對 root_path）：更短，但依賴 Flask 相對解析約定，可讀性差；棄用。
- 把 `static/` 搬入 `campus/`：改動目錄結構與部署路徑，超出最小修復範圍；棄用。

## 測試策略（TDD）

1. RED：新增 `tests/test_static_assets.py`，用既有 conftest 臨時庫 fixture 斷言 `/static/img/hero.jpg`、`/static/css/site.css`、`/static/js/app.js` 返回 200（hero.jpg 另斷言響應體非空），`/static/img/not-exist.jpg` 返回 404；當前應 3 條 404 失敗。
2. GREEN：實施上述單行修復後全部轉綠。
3. 全量 `python -m pytest -q`：原 57 條＋新增回歸全綠。
4. 根因消除檢查：`create_app().static_folder` 指向項目根 `static/` 且 `os.path.isdir` 為真。
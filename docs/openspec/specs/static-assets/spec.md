# static-assets Specification

## Purpose

TBD - created by archiving change fix-static-assets-404. Update Purpose after archive.

## Requirements

### Requirement: 靜態資源經 /static 路徑正常服務

應用 SHALL 在 `/static/` URL 路徑下服務項目根 `static/` 目錄中的資源（圖片、CSS、JS），與前台/後台模板中的 `/static/...` 引用一致；應用包結構調整不得改變此對外行為。

#### Scenario: 前台圖片可訪問

- **WHEN** 客戶端請求 `/static/img/hero.jpg`
- **THEN** 返回 200 且響應體非空

#### Scenario: 樣式與腳本可訪問

- **WHEN** 客戶端請求 `/static/css/site.css` 或 `/static/js/app.js`
- **THEN** 均返回 200

#### Scenario: 不存在的靜態資源

- **WHEN** 客戶端請求 `/static/img/not-exist.jpg`
- **THEN** 返回 404

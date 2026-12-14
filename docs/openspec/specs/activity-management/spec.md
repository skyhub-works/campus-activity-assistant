# activity-management Specification

## Purpose

定義後台活動的創建、編輯、刪除與四態狀態流轉（draft／published／cancelled／ended），後台列表頁的五欄展示，以及狀態變化對前台可見性的聯動規則。

## Requirements

### Requirement: 創建活動
已登錄管理員 SHALL 可通過表單創建新活動；活動名稱、舉辦學校、活動時間、類型為必填，缺失時 MUST 拒絕並提示；創建成功後狀態為 draft 並記錄創建時間。

#### Scenario: 必填齊全創建成功
- **WHEN** 管理員提交名稱、學校、時間、類型齊全的創建表單
- **THEN** 活動創建成功，狀態為 draft，創建時間被記錄，列表頁可見

#### Scenario: 缺少必填欄位
- **WHEN** 提交的創建表單缺少活動名稱或活動時間
- **THEN** 拒絕創建並提示缺失欄位，數據庫無新記錄

### Requirement: 編輯活動
有權限的管理員 SHALL 可編輯活動的內容欄位（名稱、學校、時間、類型、地點、描述等）；編輯保存後 MUST 即時生效。

#### Scenario: 編輯保存生效
- **WHEN** 管理員修改活動名稱並保存
- **THEN** 後台列表與詳情顯示新名稱；若活動為 published，前台亦顯示新名稱

### Requirement: 刪除活動
有權限的管理員 SHALL 可刪除活動；刪除 MUST 經確認步驟，刪除後活動在後台列表與前台均不可見。

#### Scenario: 確認後刪除
- **WHEN** 管理員對某活動確認刪除
- **THEN** 該活動從數據庫移除，後台列表不再顯示，前台訪問其詳情返回 404

### Requirement: 發布與取消發布
有權限的管理員 SHALL 可將 draft 活動發布（轉為 published），亦可將 published 活動取消發布（轉回 draft）；狀態變化 MUST 即時聯動前台可見性。

#### Scenario: 發布後前台可見
- **WHEN** 管理員發布一個 draft 活動
- **THEN** 活動狀態為 published，前台列表與詳情頁可訪問

#### Scenario: 取消發布後前台隱藏
- **WHEN** 管理員取消發布一個 published 活動
- **THEN** 活動狀態為 draft，前台列表不再顯示，詳情頁返回 404

### Requirement: 設置活動狀態
有權限的管理員 SHALL 可將活動狀態設置為四態之一：draft、published、cancelled、ended；非法狀態值 MUST 被拒絕（400）。

#### Scenario: 設置為已取消
- **WHEN** 管理員將 published 活動狀態設置為 cancelled
- **THEN** 狀態更新為 cancelled，前台不再顯示該活動

#### Scenario: 設置為已結束
- **WHEN** 管理員將活動狀態設置為 ended
- **THEN** 狀態更新為 ended，前台不再顯示該活動

#### Scenario: 非法狀態值
- **WHEN** 提交不在四態集合內的狀態值
- **THEN** 返回 400，活動狀態不變

### Requirement: 後台活動列表五欄
後台活動列表頁 SHALL 展示五欄：活動名稱、舉辦學校、活動時間、當前狀態、創建時間；列表範圍按角色權限過濾（super 全部、normal 本校）。

#### Scenario: 五欄齊全
- **WHEN** 管理員打開後台活動列表頁
- **THEN** 每行活動顯示名稱、學校、活動時間、當前狀態與創建時間五欄

### Requirement: 前台僅顯示已發布活動
前台列表、搜索、篩選與詳情 SHALL 僅呈現 published 狀態的活動；任何非 published 狀態的活動 MUST 不對前台可見。

#### Scenario: 非發布狀態前台隱藏
- **WHEN** 活動處於 draft、cancelled 或 ended 狀態
- **THEN** 前台列表／搜索／篩選結果不含該活動，詳情頁返回 404

#### Scenario: 前台既有行為不變
- **WHEN** 用戶使用前台關鍵詞搜索、學校／類型篩選與詳情頁
- **THEN** 行為與重構前一致，僅 published 活動參與結果

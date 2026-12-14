# admin-authorization Specification

## Purpose

定義超級管理員（super）與普通管理員（normal）兩級權限邊界：super 管理所有活動與管理員賬號，normal 僅能管理自己負責學校的活動，越權操作一律攔截。

## Requirements

### Requirement: 兩級角色與學校歸屬
系統 SHALL 支持兩種管理員角色：super 與 normal；normal 賬號 MUST 綁定一所負責學校，super 不限制學校。

#### Scenario: 角色與學校落庫
- **WHEN** 創建一個 normal 管理員賬號
- **THEN** 賬號記錄包含角色 normal 與其負責學校

### Requirement: 普通管理員限本校活動
normal 管理員 SHALL 只能查看與管理自己負責學校的活動；對其他學校活動的查看詳情、編輯、刪除、狀態變更 MUST 返回 403，創建新活動時 MUST 只能歸屬本校。

#### Scenario: 列表僅見本校
- **WHEN** normal 管理員打開後台活動列表
- **THEN** 僅顯示其負責學校的活動，不含他校活動

#### Scenario: 越權操作他校活動
- **WHEN** normal 管理員對他校活動發起編輯、刪除或狀態變更
- **THEN** 返回 403，且該活動數據不變

#### Scenario: 越權查看他校活動詳情
- **WHEN** normal 管理員訪問他校活動的後台詳情／編輯頁
- **THEN** 返回 403

#### Scenario: 創建活動限本校
- **WHEN** normal 管理員提交歸屬他校的活動創建表單
- **THEN** 返回 403，不創建活動

### Requirement: 超級管理員管理所有活動
super 管理員 SHALL 可查看與管理全部學校的活動，不受學校歸屬限制。

#### Scenario: super 列表見全部
- **WHEN** super 管理員打開後台活動列表
- **THEN** 顯示所有學校的活動

#### Scenario: super 操作他校活動
- **WHEN** super 管理員編輯或變更任一學校活動的狀態
- **THEN** 操作成功生效

### Requirement: 超級管理員管理管理員賬號
super 管理員 SHALL 可創建管理員賬號、啟用／停用賬號、重置密碼、指派負責學校；normal 訪問賬號管理功能 MUST 返回 403。

#### Scenario: super 創建 normal 賬號
- **WHEN** super 提交新管理員賬號（角色 normal＋負責學校）
- **THEN** 賬號創建成功，新賬號可登錄且僅能管理該校活動

#### Scenario: 停用賬號即時生效
- **WHEN** super 停用某 normal 賬號
- **THEN** 該賬號無法再登錄，其已登錄會話的後續後台請求被拒絕

#### Scenario: normal 越權訪問賬號管理
- **WHEN** normal 管理員訪問賬號管理頁面或提交賬號管理操作
- **THEN** 返回 403，賬號數據不變

### Requirement: 初始管理員賬號種入
系統初始化 SHALL 在管理員表為空時種入 1 個 super 賬號與每所學校各 1 個 normal 賬號；預設憑證 MUST 記錄於 README 並提示上線前修改。

#### Scenario: 首次初始化種入賬號
- **WHEN** 在空數據庫上執行初始化
- **THEN** 存在 1 個 super 與 4 個 normal（每校 1 個）賬號，均可用預設憑證登錄

#### Scenario: 重複初始化不覆蓋
- **WHEN** 管理員表已有數據時再次執行初始化
- **THEN** 不重複種入、不覆蓋已修改的密碼或角色

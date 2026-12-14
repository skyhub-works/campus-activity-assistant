# Tasks

## 1. 基線確認與前後台結構分離

- [x] 1.1 重構前運行 `python -m pytest -q` 確認 4 個前台基線測試全綠，記錄輸出作為基線證據 <!-- comet-task:ebabe1e1-274b-48ca-9160-be431c7a2b7b -->
- [x] 1.2 創建 `campus/` 應用包（`__init__.py` create_app、`db.py`、`front/`、`admin/` Blueprint 骨架），將前台路由與模板遷入 `front/`，`app.py` 改為薄入口；驗證：前台 4 測試（適配 import 後）全綠且 `/`、`/activity/<id>` 行為不變 <!-- comet-task:bdb80dc7-6e3e-409d-a569-398c1105c046 -->
- [x] 1.3 靜態資源分區（`static/admin/`）並確認前台頁面樣式與收藏腳本引用不受影響；驗證：前台測試綠＋首頁 HTML 正常引用資源 <!-- comet-task:5e315fbd-d31e-4947-a5f0-5c2724955e94 -->

## 2. 數據層：created_at 遷移與管理員表

- [x] 2.1 在 `campus/db.py` 實現冪等遷移：`activities` 加 `created_at` 欄並回填存量行、新建 `admins` 表；驗證：新增遷移測試覆蓋「舊庫升級不丟數據」「重複初始化不重複加欄」 <!-- comet-task:9f3a0191-9a71-427a-8c7a-e750eccbe3d6 -->
- [x] 2.2 實現管理員種子（表空時種入 1 super＋每校 1 normal，Werkzeug 雜湊密碼）；驗證：種子測試斷言賬號數量、角色、學校歸屬、密碼非明文，且重複初始化不覆蓋已改密碼 <!-- comet-task:ffa72665-4c2d-4a87-be3f-8fddeaea23d1 -->

## 3. 管理員鑑權（admin-auth）

- [x] 3.1 實現 `campus/admins.py`（賬號查詢／憑證校驗）與 `campus/auth.py`（login_required、當前管理員按請求重載並校驗 is_active）；驗證：單元測試覆蓋憑證校驗與停用賬號拒登 <!-- comet-task:6ebe4ca8-1360-4db3-b1be-e0c27020d6c6 -->
- [x] 3.2 實現 `/admin` 入口、登錄頁、登錄／登出路由與模板（session.clear 後寫入 admin_id，SECRET_KEY 讀環境變量）；驗證：鑑權測試覆蓋 admin-auth spec 全部場景（未登錄跳轉、錯誤憑證提示、登出失效、未登錄 POST 拒絕且無數據變更） <!-- comet-task:f3e1af7f-7776-4026-bb32-a41d0f41dca5 -->

## 4. 權限與賬號管理（admin-authorization）

- [x] 4.1 實現 super_required 裝飾器與 `can_manage` 歸屬檢查，活動列表按角色過濾（super 全量／normal 本校）；驗證：權限測試覆蓋 normal 越權 403（編輯／刪除／狀態／詳情／創建他校）與 super 全量操作 <!-- comet-task:79c0adc1-356c-4bd1-97b2-93174ee986e4 -->
- [x] 4.2 實現 super 賬號管理頁與路由（創建／啟用停用／重置密碼／指派學校）；驗證：測試覆蓋 super 創建 normal 可登錄限本校、停用即時生效（含已登錄會話）、normal 訪問賬號管理 403 <!-- comet-task:486f078a-6027-4334-9799-261d293c53a8 -->

## 5. 活動管理（activity-management）

- [x] 5.1 實現活動創建／編輯表單與路由（必填校驗、創建默認 draft＋created_at、normal 創建強制本校）；驗證：測試覆蓋必填缺失拒絕、創建成功落庫、編輯即時生效 <!-- comet-task:bd9cd39f-0113-4369-bd5f-b7c0b3aaad7c -->
- [x] 5.2 實現刪除（含確認步驟）、發布／取消發布、設置四態狀態路由（非法值 400）；驗證：測試覆蓋刪除後前台 404、發布→前台可見、取消發布／cancelled／ended→前台隱藏、非法狀態 400 <!-- comet-task:49e0d035-e4cc-4754-aad7-3927184d9ba3 -->
- [x] 5.3 實現後台活動列表頁五欄（名稱／學校／活動時間／狀態／創建時間）與操作入口；驗證：測試斷言五欄齊全且列表範圍符合角色權限 <!-- comet-task:d738729e-3929-42ee-aee2-0f94cdd29c10 -->

## 6. 文檔與集成驗證

- [x] 6.1 更新 README：後台入口與預設賬號（含上線前修改警告）、權限說明、新目錄結構、運行／測試方式、staging 說明；驗證：文檔與實際路由／賬號一致，按文檔命令可啟動 <!-- comet-task:e5de1e99-a812-4a95-bd0f-336fd4981a1c -->
- [x] 6.2 核對 CI 工作流可跑新測試結構（必要時補 SECRET_KEY 等環境變量）；驗證：本地按 CI 同款命令 `python -m pytest -q` 全綠（基線 4＋新增測試） <!-- comet-task:a8229b9c-5ffe-437e-afd8-143820435d42 -->

## 7. 集成審查修復（Verify 第 1 輪失敗項；7.1/7.2 經第 2 輪復驗重開）

- [x] 7.1 修復 CRITICAL：`activities.html` 刪除確認框存儲型 XSS（標題可突破內聯 JS，normal→super 提權路徑）；第 2 輪復驗發現 `|tojson` 置於雙引號屬性內被 JSON 外層 `"` 截斷（N1：確認框失效＋雙引號標題仍可注入事件處理器），需改單引號屬性＋`|tojson`（`'` 轉義為 \u0027）；驗證：回歸測試升級為 DOM 級斷言（HTML 解析器：onsubmit 完整性、無額外事件屬性、confirm 參數 JSON 可解析且含原標題），覆蓋單引號與雙引號 payload <!-- comet-task:508d096f-697b-4228-992e-59b28bdcfc9c -->
- [x] 7.2 修復 IMPORTANT：`activity_new`／`activity_edit` 對 `capacity` 增加服務端非負整數校驗（非數字/負數拒絕並提示，走必填缺失同款重渲染分支）；第 2 輪復驗發現 `isdigit()` 放行 Unicode 數字（N2：²/全形落庫 TEXT），需 `isascii() and isdigit()` 聯校；驗證：測試覆蓋 `capacity=abc`／負數／Unicode 數字被拒且不入庫、合法值正常寫入 <!-- comet-task:c005934f-a48b-4b12-aba1-fb0dec93e653 -->
- [x] 7.3 修復 MINOR：`create_activity` 強制 `registered=0`（與編輯路徑「registered 不由表單變更」不變量對齊）；驗證：新增測試斷言 POST 附帶 `registered=99999` 後落庫為 0 <!-- comet-task:acc4fb4a-3116-456c-bb20-68afbe8ae5fd -->
- [x] 7.4 修復 MINOR：`activity_new`／`activity_edit` 對所有角色統一 `school∈SCHOOLS`、`category∈CATEGORIES` 白名單校驗（非法拒絕並提示）；驗證：新增測試覆蓋 super 提交非法 school/category 被拒、合法枚舉正常 <!-- comet-task:990b2133-f95f-40a9-866c-5d9171b1501e -->

## Workflow follow-up

- Verify 通過並完成獨立審查後歸檔本 change。
- 交付階段取得用戶 Render 授權後完成 staging 部署與線上驗證（SECRET_KEY 配置、預設密碼修改提示）。
- 按用戶選定的交付方式完成 local／push／PR 收尾。
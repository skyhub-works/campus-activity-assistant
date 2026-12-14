---
change: add-admin-backend
design-doc: docs/openspec/changes/add-admin-backend/design.md
base-ref: f29b762d131e5d6a32445caf69ff95e57014ee13
archived-with: 2026-12-14-add-admin-backend
---

# 實施計劃 — add-admin-backend

<!-- comet-task-authority: docs/openspec/changes/add-admin-backend/tasks.md -->

設計依據：唯一 Design Doc（D1–D6＋R1–R6，已批准）。任務權威：上方 tasks.md（18 任務，含 Verify 第 1 輪審查修復 7.1–7.4，勾選只在該文件）。配置：autonomous / tdd / standard；工作區 current（feature/admin-backend）。TDD：每組先寫失敗測試（RED）再實現轉綠（GREEN），保留真實輸出。

## 階段 A：基線與結構分離（任務 1.1–1.3）

<!-- comet-task-ref:ebabe1e1-274b-48ca-9160-be431c7a2b7b -->
<!-- comet-task-ref:bdb80dc7-6e3e-409d-a569-398c1105c046 -->
<!-- comet-task-ref:5e315fbd-d31e-4947-a5f0-5c2724955e94 -->

1. 跑 `python -m pytest -q` 記錄 4 passed 基線（.venv 環境）。
2. 建 `campus/` 包：`db.py`（DB 常量＋_conn＋init_db 原邏輯遷移）、`models.py`（query/get 原樣）、`__init__.py` create_app（SECRET_KEY 環境變量＋開發缺省、註冊 Blueprint、init_db）、`front/`（routes＋templates 原樣遷移）、`admin/` 骨架。
3. `app.py` 改薄入口；刪除頂層 `models.py`；`tests/test_app.py` 僅改 patch 點為 `campus.db.DB`，斷言不變；復跑 4 測試綠。
4. `static/admin/` 目錄＋admin.css 佔位；前台資源引用不變。
- 約束：前台路由/模板/靜態引用行為零變化；此階段不引入後台功能。
- 驗收：4 測試綠；`/` 與 `/activity/<id>` 響應與基線一致。
- 風險與回退：遷移破壞 import 時以基線測試為準即時修復；結構改動未提交前可整體回退文件。

## 階段 B：數據層（任務 2.1–2.2）

<!-- comet-task-ref:9f3a0191-9a71-427a-8c7a-e750eccbe3d6 -->
<!-- comet-task-ref:ffa72665-4c2d-4a87-be3f-8fddeaea23d1 -->

1. RED：`tests/test_db_migration.py` — 舊 schema 庫升級後數據不丟、created_at 回填、重複 init 不重複加欄；種子數量/角色/學校/密碼非明文/重複 init 不覆蓋。
2. GREEN：`db.py` PRAGMA 檢測加欄＋回填＋admins 建表＋種子（werkzeug scrypt）；全部在單事務。
- 驗收：遷移與種子測試綠；既有測試不受影響。
- 失敗處理：ALTER 異常即拋錯（事務回滾），不留半遷移態。

## 階段 C：鑑權（任務 3.1–3.2）

<!-- comet-task-ref:6ebe4ca8-1360-4db3-b1be-e0c27020d6c6 -->
<!-- comet-task-ref:f3e1af7f-7776-4026-bb32-a41d0f41dca5 -->

1. RED：`tests/test_admin_auth.py` — admin-auth spec 全部場景（入口跳轉、登錄成功/失敗/停用、未登錄 GET 302/非 GET 401 且無數據變更、登出失效、密碼雜湊）。
2. GREEN：`admins.py`（get_by_username/authenticate/is_active）、`auth.py`（current_admin 每請求重載、login_required）、admin Blueprint login/logout/入口路由＋login.html。
3. `tests/conftest.py` 增 login helper 與 super_client/normal_client fixture。
- 高風險（鑑權）：失敗路徑＝憑證錯不建會話、停用賬號拒登、會話固定以 session.clear 防；測試逐一覆蓋。
- 驗收：spec 場景全綠。

## 階段 D：權限與賬號管理（任務 4.1–4.2）

<!-- comet-task-ref:79c0adc1-356c-4bd1-97b2-93174ee986e4 -->
<!-- comet-task-ref:486f078a-6027-4334-9799-261d293c53a8 -->

1. RED：`tests/test_admin_permissions.py` — normal 越權 403（編輯/刪除/狀態/詳情/創建他校/賬號管理）、super 全量、列表角色過濾、super 創建 normal、停用即時生效（含已登錄會話）。
2. GREEN：super_required、can_manage、列表 SQL 過濾；admins 管理路由＋admins.html（創建/toggle/reset-password/school）。
- 高風險（越權）：所有寫路由先 can_manage；測試直接構造他校 id 請求驗證 403 且數據不變。
- 驗收：spec 場景全綠。

## 階段 E：活動管理（任務 5.1–5.3）

<!-- comet-task-ref:bd9cd39f-0113-4369-bd5f-b7c0b3aaad7c -->
<!-- comet-task-ref:49e0d035-e4cc-4754-aad7-3927184d9ba3 -->
<!-- comet-task-ref:d738729e-3929-42ee-aee2-0f94cdd29c10 -->

1. RED：`tests/test_activity_management.py` — 創建必填校驗/默認 draft＋created_at、編輯生效、刪除確認後前台 404、發布/取消發布/四態設置/非法 400、前台聯動、五欄列表。
2. GREEN：models 後台查詢＋CRUD/狀態函數；admin 路由 new/edit/delete/publish/unpublish/status；activities.html（五欄＋操作）＋activity_form.html。
- 驗收：spec 場景全綠；前台 4 測試仍綠。

## 階段 F：文檔與集成（任務 6.1–6.2）

<!-- comet-task-ref:e5de1e99-a812-4a95-bd0f-336fd4981a1c -->
<!-- comet-task-ref:a8229b9c-5ffe-437e-afd8-143820435d42 -->

1. README 更新（後台入口/預設賬號警告/權限/目錄/運行測試/staging）。
2. 核對 ci.yml 可跑新結構（現狀已滿足則不改）；全量 `python -m pytest -q` 綠。
- 驗收：文檔與實際一致；全量測試綠。

## 階段 G：集成審查修復（任務 7.1–7.4，Verify 第 1 輪失敗項）

<!-- comet-task-ref:508d096f-697b-4228-992e-59b28bdcfc9c -->
<!-- comet-task-ref:c005934f-a48b-4b12-aba1-fb0dec93e653 -->
<!-- comet-task-ref:acc4fb4a-3116-456c-bb20-68afbe8ae5fd -->
<!-- comet-task-ref:990b2133-f95f-40a9-866c-5d9171b1501e -->

獨立集成審查（CodeReview 子代理）第 1 輪結論 NOT PASSED：1 CRITICAL＋1 IMPORTANT＋2 MINOR，均已實證復現。第 2 輪修復後復驗：7.3/7.4 確認已修復；7.1 修復手法錯誤（N1 CRITICAL：tojson 返回 Markup 不再經 autoescape，JSON 外層 `"` 截斷雙引號 HTML 屬性→確認框失效＋雙引號標題仍可注入事件處理器）；7.2 邊界缺口（N2 MINOR：isdigit 放行 Unicode 數字落庫 TEXT）。7.1/7.2 重開，本階段續修。修復均屬已批准設計的安全/正確性補齊，不擴大範圍。

1. RED：`tests/test_review_fixes.py` — ①惡意標題 `x');alert(1);//` 創建後列表頁 onsubmit 無 JS 突破（tojson 轉義字面量）；②capacity=abc/負數被拒不入庫、合法值寫入；③創建附帶 registered=99999 落庫為 0；④super 非法 school/category 被拒、合法枚舉正常。
2. GREEN：
   - 7.1 `activities.html` 刪除確認改**單引號屬性**＋`|tojson`：`onsubmit='return confirm({{ ("確認刪除活動「" ~ r[1] ~ "」？刪除後不可恢復。")|tojson }});'`（tojson 將 `'` 轉義為 \u0027、`<>&` 轉義為 \uXXXX，單引號屬性內安全；`"` 保留在屬性內不截斷）。回歸測試升級為 DOM 級：HTMLParser 解析刪除 form，斷言 onsubmit 以 `return confirm("` 開頭、`);` 結尾，confirm 參數 json.loads 可解析且含原標題，form 無 onmouseover 等額外事件屬性；覆蓋單引號 `x');alert(1);//` 與雙引號 `x"y" onmouseover=alert(1) z="` payload。
   - 7.2 `activity_new`/`activity_edit` 服務端 capacity 校驗改 `raw.isascii() and raw.isdigit()`（擋 Unicode 數字），拒絕走必填缺失同款 flash 重渲染分支。
   - 7.3 `create_activity` vals 對 registered 強制 0（已完成，復驗確認）。
   - 7.4 兩路由對所有角色統一 `school in models.SCHOOLS`、`category in models.CATEGORIES` 白名單（已完成，復驗確認）。
- 高風險（XSS/輸入校驗）：修復後任務級自審＋全量回歸；Verify 第 3 輪需確認修復有效。
- 驗收：新增/升級回歸測試先 RED 後 GREEN；全量 `python -m pytest -q` 綠。

## 審查與提交

- standard：階段 C/D（鑑權/權限高風險）完成後做任務級審查；Verify 階段獨立最終集成審查（CodeReview 子代理；第 1 輪 NOT PASSED，第 2 輪復驗 7.3/7.4 通過、7.1/7.2 重開續修，修復後再復驗）。
- 每階段完成勾選 tasks.md 對應項（state task-complete），記錄 checkpoint；全部完成後 complete-build 提交真實檢查報告。
- 約束：不擴大範圍（Issue#2 收藏缺陷不動）；不新增第三方依賴；產物語言 zh-CN。

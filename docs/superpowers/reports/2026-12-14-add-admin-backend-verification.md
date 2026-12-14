# 驗證報告 — add-admin-backend

- change：add-admin-backend（澳門校園活動助手・後台管理系統）
- 日期：2026-12-14
- 工作區：current（feature/admin-backend），base-ref `f29b762d131e5d6a32445caf69ff95e57014ee13`
- 配置：autonomous / tdd / standard；產物語言 zh-CN
- 驗收結論：**通過（PASS）**（第 3 輪；前兩輪失敗項均已修復並經獨立復驗確認）

## 1. 驗收範圍與結論

8 項原始需求全部實現並經驗收：

| # | 需求 | 結論 | 證據 |
|---|------|------|------|
| 1 | 管理員後台入口 `/admin` | ✅ | 未登錄 302 → `/admin/login`（test_admin_auth＋實機驗證） |
| 2 | 管理員登錄 | ✅ | 憑證正確/錯誤/停用三分支（test_admin_auth 11 測試） |
| 3 | 身份驗證 | ✅ | Flask 簽名 session；每請求重載賬號＋is_active；未登錄 GET 302/非 GET 401 且無數據變更 |
| 4 | 活動創建/編輯/刪除/發布/取消發布/設置狀態 | ✅ | test_activity_management 10 測試；四態非法值 400；刪除經確認步驟 |
| 5 | 後台列表五欄 | ✅ | 名稱/學校/時間/狀態/創建時間（五欄斷言＋角色過濾） |
| 6 | 兩級權限 | ✅ | test_admin_permissions 13 測試：normal 越權 403 數據不變、super 全量＋賬號管理（創建/啟停/重置密碼/指派學校）、停用即時生效 |
| 7 | 前後台代碼分離 | ✅ | campus/ 包＋雙 Blueprint（front/admin）、模板/靜態分區；前台 4 基線測試行為零變化 |
| 8 | README 更新 | ✅ | 入口/預設賬號表/安全警告/權限/四態/新目錄/運行測試/staging，與實際一致 |

## 2. 規格驗證（openspec-verify-change 方法）

- 三份 delta spec（admin-auth 5 需求 9 場景、admin-authorization 5 需求 12 場景、activity-management 7 需求 12 場景，共 17 需求 33 場景）逐場景核對，全部有對應自動化測試映射，無未覆蓋場景。
- `comet classic openspec -- validate add-admin-backend`：valid=true，issues=[]。
- tasks.md：18/18 完成（含第 7 節審查修復 4 項；7.1/7.2 經第 2 輪復驗重開後第 3 輪續修完成）。
- 設計一致性：D1–D6＋R1–R6 與實現一致（應用工廠/雙 Blueprint、session＋scrypt、裝飾器權限、四態、冪等加欄遷移單事務、種子僅表空種入），第 1 輪獨立審查確認達標。

## 3. 測試與實機證據

- 全量 `python -m pytest -q`（CI 同款命令，.venv Python 3.11）：**57 passed**（前台基線 4＋遷移/種子 6＋鑑權 11＋活動管理 10＋權限/賬號 13＋審查修復回歸 13）。
- TDD 真實 RED→GREEN：B 6 failed→10 passed；C ImportError→21 passed；E 10 failed→31 passed；D 10 failed→44 passed；G 第 2 輪 9 failed→55 passed；G 第 3 輪（DOM 級斷言升級）4 failed→57 passed。
- 實機驗證（Build 階段）：`python app.py` 啟動後 `/admin`→302、`/`→200、`/admin/login`→200；存量 data.db 冪等遷移（activities 加 created_at 回填、9 筆保留、admins 種入 5 賬號）。
- CI 兼容：ci.yml test job 自動發現新測試結構，無需改動；deploy-staging 沿用現狀（交付階段配置 hook）。

## 4. 獨立最終集成審查（CodeReview 子代理，standard）

- **第 1 輪（全量 diff）**：NOT PASSED。CRITICAL＝activities.html 刪除確認 onsubmit 內聯 JS 插值存儲型 XSS（normal→super 提權路徑）；IMPORTANT＝capacity 無服務端校驗可致前台詳情頁持久 500；MINOR＝registered 創建可注入、school/category 缺白名單。遷移/鑑權/越權/分離/規格覆蓋確認達標。→ verify-fail 回 Build（verifyFailures=1），新增任務 7.1–7.4 修復。
- **第 2 輪（修復復驗）**：NOT PASSED。7.3/7.4 確認已修復；7.1 修復手法錯誤（N1 CRITICAL：`|tojson` 返回 Markup 不經 autoescape，JSON 外層 `"` 截斷雙引號 HTML 屬性→確認框失效＋雙引號標題仍可注入事件處理器；子串斷言假陽性）；7.2 邊界缺口（N2 MINOR：isdigit 放行 Unicode 數字落庫 TEXT）。→ verify-fail 回 Build（verifyFailures=2），7.1/7.2 重開續修。
- **第 3 輪（N1/N2 復驗）**：**PASSED**。N1 修復＝單引號屬性＋`|tojson`（`'`→`\u0027`、`<>&`→`\uXXXX`，屬性不截斷、無事件注入）；審查者獨立對抗性實測 8 組 payload（單引號/雙引號/`</script>`/反斜槓/字面 `\u0027` 雙重解碼/混合字符）全部無突破，17 個刪除 form 確認框功能完整。N2 修復＝`isascii() and isdigit()`，Unicode 數字（²/全形/阿拉伯-印度/數學粗體）全部被拒不入庫。回歸斷言升級 DOM 級（HTMLParser 屬性集白名單＋onsubmit 形態＋confirm 參數 JSON 可解析且含原標題），評估足以防止再次假陽性。無新發現問題。

## 5. 已接受偏差與已知限制

1. **執行順序 E 先於 D**：權限越權測試需活動路由先存在，RED 才是真實越權成功而非 404；任務內容與範圍不變（記錄於 checkpoint）。
2. **detail.html 除零防護**：新建活動 capacity 默認 0，前台報名進度加 `if a.capacity else 0` 防護；屬「發布後前台詳情可訪問」場景的必要修復，既有種子行為不變。
3. **CSRF token 缺省**：依賴 Flask session cookie SameSite=Lax 默認防護，與已批准設計記錄一致（已知限制，不擴大範圍）。
4. **Tailwind CDN 無 SRI**：與前台既有慣例及已批准設計一致（已知限制）。
5. **預設密碼 admin123 僅供演示**：README 已含安全警告，上線（含 staging）前必須全部重置並配置 SECRET_KEY（交付階段跟進）。
6. **tojson ensure_ascii**：確認框中文消息在 HTML 源碼中以 `\uXXXX` 出現，瀏覽器 JS 運行時正常顯示，功能無影響。

## 6. 檢查結果

<!-- comet-check-results -->

| 检查 | 结果 | 说明 |
| --- | --- | --- |
| python -m pytest -q（CI 同款全量命令，.venv Python 3.11） | passed | 57 passed in 23.57s：前台基線 4＋遷移/種子 6＋鑑權 11＋活動管理 10＋權限/賬號 13＋審查修復回歸 13；各階段真實 TDD RED→GREEN（含第 3 輪 DOM 級斷言升級 4 failed→57 passed） |
| 規格驗證（三份 delta spec 全場景映射＋openspec validate） | passed | admin-auth 5 需求 9 場景、admin-authorization 5 需求 12 場景、activity-management 7 需求 12 場景全部有對應測試；comet classic openspec -- validate add-admin-backend：valid=true issues=[]；tasks.md 18/18；設計 D1-D6/R1-R6 與實現一致 |
| 獨立最終集成審查（CodeReview 子代理，standard，3 輪） | passed | 第 1 輪全量 diff NOT PASSED（1 CRITICAL XSS＋1 IMPORTANT capacity＋2 MINOR）→修復；第 2 輪復驗 NOT PASSED（7.3/7.4 確認修復；N1 tojson 雙引號屬性截斷 CRITICAL＋N2 Unicode 數字 MINOR）→續修；第 3 輪復驗 PASSED：單引號屬性＋tojson 經 8 組對抗 payload 實測無突破、確認框功能完整，isascii+isdigit 拒絕全部 Unicode 數字，DOM 級回歸斷言防假陽性，無新發現 |
| 實機啟動與入口驗證＋存量數據庫冪等遷移（Build 階段證據） | passed | python app.py：/admin→302 /admin/login、/→200、/admin/login→200；存量 data.db 冪等升級（created_at 加欄回填、9 活動保留、5 賬號種入）；CI 工作流兼容無需改動 |

<!-- /comet-check-results -->
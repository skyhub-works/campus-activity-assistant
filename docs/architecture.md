# 架構簡述

- 單體 Flask：app.py 路由 → models.py SQLite 查詢 → Jinja2 模板；static/js 客戶端收藏。
- 數據：activities(id,school,title,date,category,location,desc,status)；seed 9 筆 published。
- 查詢：query_activities(q,school,category) 組合 WHERE＋LIKE；get_activity(id)。
- 權限：基線無認證（用戶端公開）；Stage 1 引入 admin session＋role(super/normal)＋school scoped。
- 結構分離（Stage 1）：前台 templates/＋後台 admin/  blueprint 分離。
- 測試：tests/test_app.py（list/search/filter/detail）；收藏持久化留 hotfix TDD。
- CI：ci.yml test(pytest)＋deploy-staging(main, hook secret)。
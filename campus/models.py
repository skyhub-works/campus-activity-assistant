import sqlite3
from datetime import datetime

from campus import db

SCHOOLS = ["澳門大學", "澳門理工大學", "澳門旅遊大學", "澳門城市大學"]
CATEGORIES = ["學術講座", "文藝演出", "體育賽事", "就業招聘", "社團活動"]

# 四態狀態模型（D4）：創建默認 draft，前台僅見 published
STATUSES = ("draft", "published", "cancelled", "ended")
STATUS_LABELS = {"draft": "草稿", "published": "已發布", "cancelled": "已取消", "ended": "已結束"}
REQUIRED_FIELDS = ("title", "school", "date", "category")

_FIELDS = db.COLS.split(",")
# 可編輯內容欄位：status 經專用路由，registered 不由表單變更
EDITABLE_FIELDS = tuple(c for c in _FIELDS if c not in ("status", "registered"))
_DEFAULTS = {
    "location": "", "desc": "", "image": "hero", "organizer": "", "contact": "",
    "capacity": 0, "registered": 0, "fee": "免費", "deadline": "",
    "tags": "", "agenda": "", "longdesc": "",
}


def _value(data, col):
    v = data.get(col)
    return v if v not in (None, "") else _DEFAULTS.get(col, "")


def query_activities(q=None, school=None, category=None):
    sql = ("SELECT id,school,title,date,category,location,desc,image FROM activities "
           "WHERE status='published'")
    args = []
    if q:
        sql += " AND (title LIKE ? OR desc LIKE ?)"
        args += [f"%{q}%", f"%{q}%"]
    if school:
        sql += " AND school=?"
        args.append(school)
    if category:
        sql += " AND category=?"
        args.append(category)
    sql += " ORDER BY date DESC, id DESC"
    with db._conn() as c:
        return c.execute(sql, args).fetchall()


def get_activity(aid):
    with db._conn() as c:
        return c.execute(
            "SELECT id,school,title,date,category,location,desc,status,image,organizer,contact,"
            "capacity,registered,fee,deadline,tags,agenda,longdesc "
            "FROM activities WHERE id=? AND status='published'", (aid,)
        ).fetchone()


# ---- 後台數據訪問 ----

def admin_query_activities(school=None):
    """後台五欄列表；school 不為空時限本校（角色過濾於權限階段接入）。"""
    sql = "SELECT id,title,school,date,status,created_at FROM activities"
    args = []
    if school:
        sql += " WHERE school=?"
        args.append(school)
    sql += " ORDER BY id DESC"
    with db._conn() as c:
        return c.execute(sql, args).fetchall()


def admin_get_activity(aid):
    """後台詳情：不限狀態。"""
    with db._conn() as c:
        c.row_factory = sqlite3.Row
        r = c.execute("SELECT * FROM activities WHERE id=?", (aid,)).fetchone()
    return dict(r) if r else None


def create_activity(data):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # status 強制 draft；registered 不由表單變更（與 EDITABLE_FIELDS 不變量對齊）
    vals = ["draft" if c == "status" else 0 if c == "registered" else _value(data, c)
            for c in _FIELDS]
    with db._conn() as c:
        cur = c.execute(
            f"INSERT INTO activities ({db.COLS},created_at) VALUES ({','.join('?'*18)})",
            vals + [now],
        )
        return cur.lastrowid


def update_activity(aid, data):
    sets = ", ".join(f"{c}=?" for c in EDITABLE_FIELDS)
    vals = [_value(data, c) for c in EDITABLE_FIELDS]
    with db._conn() as c:
        c.execute(f"UPDATE activities SET {sets} WHERE id=?", vals + [aid])


def delete_activity(aid):
    with db._conn() as c:
        c.execute("DELETE FROM activities WHERE id=?", (aid,))


def set_status(aid, status):
    with db._conn() as c:
        c.execute("UPDATE activities SET status=? WHERE id=?", (status, aid))
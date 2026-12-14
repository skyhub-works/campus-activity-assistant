import os
import sqlite3

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.db")

SCHOOLS = ["澳門大學", "澳門理工大學", "澳門旅遊大學", "澳門城市大學"]
CATEGORIES = ["學術講座", "文藝演出", "體育賽事", "就業招聘", "社團活動"]

SEED = [
    ("澳門大學", "人工智能與社會講座", "2026-01-10", "學術講座", "澳大禮賓館", "探討 AI 對社會的影響。", "published"),
    ("澳門理工大學", "校園歌手大賽", "2026-01-15", "文藝演出", "理工體育館", "年度校園歌手選拔。", "published"),
    ("澳門旅遊大學", "旅遊業就業博覽", "2026-01-18", "就業招聘", "旅大展覽廳", "旅遊酒店業招聘對接。", "published"),
    ("澳門城市大學", "籃球友誼賽", "2026-01-20", "體育賽事", "城大體育館", "校際籃球友誼賽。", "published"),
    ("澳門大學", "機器人工作坊", "2026-01-22", "社團活動", "澳大實驗樓", "動手組裝入門機器人。", "published"),
    ("澳門理工大學", "設計思維講座", "2026-01-25", "學術講座", "理工演講廳", "設計思維方法論。", "published"),
    ("澳門旅遊大學", "廚藝展示日", "2026-01-28", "文藝演出", "旅大實習廚房", "學生廚藝成果展示。", "published"),
    ("澳門城市大學", "創業分享會", "2026-02-01", "就業招聘", "城大會議廳", "校友創業經驗分享。", "published"),
    ("澳門大學", "馬拉松訓練營", "2026-02-05", "體育賽事", "澳大運動場", "備戰校園馬拉松。", "published"),
]


def _conn():
    return sqlite3.connect(DB)


def init_db():
    with _conn() as c:
        c.execute(
            "CREATE TABLE IF NOT EXISTS activities ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, school TEXT, title TEXT, date TEXT, "
            "category TEXT, location TEXT, desc TEXT, status TEXT)"
        )
        if c.execute("SELECT COUNT(*) FROM activities").fetchone()[0] == 0:
            c.executemany(
                "INSERT INTO activities (school,title,date,category,location,desc,status) VALUES (?,?,?,?,?,?,?)",
                SEED,
            )


def query_activities(q=None, school=None, category=None):
    sql = "SELECT id,school,title,date,category,location,desc FROM activities WHERE status='published'"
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
    with _conn() as c:
        return c.execute(sql, args).fetchall()


def get_activity(aid):
    with _conn() as c:
        return c.execute(
            "SELECT id,school,title,date,category,location,desc FROM activities WHERE id=? AND status='published'",
            (aid,),
        ).fetchone()
"""管理員賬號數據訪問＋密碼雜湊校驗。"""
import sqlite3
from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from campus import db


def _row_to_dict(row):
    return dict(row) if row is not None else None


def get_by_username(username):
    with db._conn() as c:
        c.row_factory = sqlite3.Row
        row = c.execute("SELECT * FROM admins WHERE username=?", (username,)).fetchone()
    return _row_to_dict(row)


def get_by_id(admin_id):
    with db._conn() as c:
        c.row_factory = sqlite3.Row
        row = c.execute("SELECT * FROM admins WHERE id=?", (admin_id,)).fetchone()
    return _row_to_dict(row)


def authenticate(username, password):
    """憑證正確返回賬號 dict（含停用賬號，由調用方判斷 is_active），否則 None。"""
    row = get_by_username(username)
    if row is None or not check_password_hash(row["password_hash"], password):
        return None
    return row


def hash_password(password):
    return generate_password_hash(password)


# ---- 賬號管理（super 專用路由調用） ----

def list_admins():
    with db._conn() as c:
        c.row_factory = sqlite3.Row
        rows = c.execute("SELECT * FROM admins ORDER BY id").fetchall()
    return [dict(r) for r in rows]


def create_admin(username, password, role, school):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with db._conn() as c:
        cur = c.execute(
            "INSERT INTO admins (username,password_hash,role,school,is_active,created_at) "
            "VALUES (?,?,?,?,1,?)",
            (username, hash_password(password), role, school, now),
        )
        return cur.lastrowid


def set_active(admin_id, active):
    with db._conn() as c:
        c.execute("UPDATE admins SET is_active=? WHERE id=?", (1 if active else 0, admin_id))


def reset_password(admin_id, password):
    with db._conn() as c:
        c.execute("UPDATE admins SET password_hash=? WHERE id=?", (hash_password(password), admin_id))


def set_school(admin_id, school):
    with db._conn() as c:
        c.execute("UPDATE admins SET school=? WHERE id=?", (school, admin_id))
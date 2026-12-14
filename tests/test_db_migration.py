"""數據層遷移與管理員種子測試（任務 2.1／2.2）。

覆蓋：舊庫升級不丟數據、created_at 回填、重複初始化不重複加欄；
種子數量／角色／學校歸屬／密碼非明文／重複初始化不覆蓋已改密碼。
"""
import pytest
from werkzeug.security import check_password_hash

from campus import db


@pytest.fixture(autouse=True)
def _db(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB", str(tmp_path / "test.db"))


def _make_legacy_db():
    """構造重構前的舊 schema 庫（17 欄、無 created_at），含一筆存量活動。"""
    with db._conn() as c:
        c.execute(
            "CREATE TABLE activities ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, school TEXT, title TEXT, date TEXT, "
            "category TEXT, location TEXT, desc TEXT, status TEXT, image TEXT, organizer TEXT, "
            "contact TEXT, capacity INTEGER, registered INTEGER, fee TEXT, deadline TEXT, "
            "tags TEXT, agenda TEXT, longdesc TEXT)"
        )
        c.execute(
            "INSERT INTO activities (school,title,date,category,status) VALUES (?,?,?,?,?)",
            ("澳門大學", "存量活動", "2026-01-01", "學術講座", "published"),
        )


def _columns(table):
    with db._conn() as c:
        return [r[1] for r in c.execute(f"PRAGMA table_info({table})")]


def test_legacy_upgrade_keeps_data_and_backfills_created_at():
    _make_legacy_db()
    db.init_db()
    assert "created_at" in _columns("activities")
    with db._conn() as c:
        rows = c.execute("SELECT title, created_at FROM activities").fetchall()
    assert len(rows) == 1  # 存量不丟、不重複種入
    assert rows[0][0] == "存量活動"
    assert rows[0][1]  # 存量行 created_at 已回填非空


def test_reinit_does_not_duplicate_column_or_rows():
    db.init_db()
    db.init_db()
    assert _columns("activities").count("created_at") == 1
    with db._conn() as c:
        assert c.execute("SELECT COUNT(*) FROM activities").fetchone()[0] == len(db.SEED)
        assert c.execute("SELECT COUNT(*) FROM admins").fetchone()[0] == 5


def test_new_db_seed_rows_have_created_at():
    db.init_db()
    with db._conn() as c:
        nulls = c.execute(
            "SELECT COUNT(*) FROM activities WHERE created_at IS NULL OR created_at=''"
        ).fetchone()[0]
    assert nulls == 0


def test_admin_seed_roles_and_schools():
    db.init_db()
    with db._conn() as c:
        rows = c.execute(
            "SELECT username, role, school, is_active FROM admins ORDER BY id"
        ).fetchall()
    by_name = {r[0]: r for r in rows}
    assert len(rows) == 5
    assert by_name["admin"][1] == "super"
    assert by_name["admin"][2] is None
    expected = {
        "um_admin": "澳門大學",
        "mpu_admin": "澳門理工大學",
        "utm_admin": "澳門旅遊大學",
        "cityu_admin": "澳門城市大學",
    }
    for username, school in expected.items():
        assert by_name[username][1] == "normal"
        assert by_name[username][2] == school
    assert all(r[3] == 1 for r in rows)


def test_admin_seed_password_hashed_not_plaintext():
    db.init_db()
    with db._conn() as c:
        hashes = [r[0] for r in c.execute("SELECT password_hash FROM admins")]
    for h in hashes:
        assert h != "admin123"
        assert check_password_hash(h, "admin123")


def test_reinit_does_not_overwrite_changed_password():
    db.init_db()
    with db._conn() as c:
        c.execute("UPDATE admins SET password_hash='custom-hash' WHERE username='admin'")
    db.init_db()
    with db._conn() as c:
        h = c.execute(
            "SELECT password_hash FROM admins WHERE username='admin'"
        ).fetchone()[0]
    assert h == "custom-hash"
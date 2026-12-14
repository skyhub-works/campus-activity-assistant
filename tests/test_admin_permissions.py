"""權限與賬號管理測試（任務 4.1／4.2，admin-authorization spec 場景）。

seed 活動：1=澳大「人工智能與社會講座」、2=理工「校園歌手大賽」（均 published）。
normal_client 為 um_admin（澳門大學）。
"""
import sqlite3

from campus import db


def _admin_row(username):
    with db._conn() as c:
        c.row_factory = sqlite3.Row
        r = c.execute("SELECT * FROM admins WHERE username=?", (username,)).fetchone()
    return dict(r) if r else None


def _activity(aid):
    with db._conn() as c:
        c.row_factory = sqlite3.Row
        r = c.execute("SELECT * FROM activities WHERE id=?", (aid,)).fetchone()
    return dict(r) if r else None


def _counts():
    with db._conn() as c:
        return (
            c.execute("SELECT COUNT(*) FROM activities").fetchone()[0],
            c.execute("SELECT COUNT(*) FROM admins").fetchone()[0],
        )


def _form(**over):
    base = {
        "title": "權限測試活動", "school": "澳門大學", "date": "2026-03-01",
        "category": "學術講座",
    }
    base.update(over)
    return base


# ---- normal 限本校 ----

def test_normal_list_only_own_school(normal_client):
    text = normal_client.get("/admin/activities").get_data(as_text=True)
    assert "人工智能與社會講座" in text
    assert "校園歌手大賽" not in text


def test_normal_edit_other_school_403_no_change(normal_client):
    assert normal_client.get("/admin/activities/2/edit").status_code == 403
    r = normal_client.post("/admin/activities/2/edit", data=_form(title="越權改名"))
    assert r.status_code == 403
    assert _activity(2)["title"] == "校園歌手大賽"


def test_normal_delete_other_school_403_no_change(normal_client):
    r = normal_client.post("/admin/activities/2/delete")
    assert r.status_code == 403
    assert _activity(2) is not None


def test_normal_status_other_school_403_no_change(normal_client):
    for path, data in (
        ("/admin/activities/2/publish", None),
        ("/admin/activities/2/unpublish", None),
        ("/admin/activities/2/status", {"status": "cancelled"}),
    ):
        r = normal_client.post(path, data=data)
        assert r.status_code == 403
    assert _activity(2)["status"] == "published"


def test_normal_create_other_school_403(normal_client):
    before, _ = _counts()
    r = normal_client.post("/admin/activities/new", data=_form(school="澳門理工大學"))
    assert r.status_code == 403
    assert _counts()[0] == before


def test_normal_create_own_school_ok(normal_client):
    r = normal_client.post("/admin/activities/new", data=_form())
    assert r.status_code == 302
    with db._conn() as c:
        r2 = c.execute("SELECT school FROM activities ORDER BY id DESC LIMIT 1").fetchone()
    assert r2[0] == "澳門大學"


# ---- super 全量 ----

def test_super_list_all_schools(super_client):
    text = super_client.get("/admin/activities").get_data(as_text=True)
    for title in ("人工智能與社會講座", "校園歌手大賽", "旅遊業就業博覽", "籃球友誼賽"):
        assert title in text


def test_super_edit_other_school_ok(super_client):
    r = super_client.post("/admin/activities/2/edit", data=_form(title="super 改名", school="澳門理工大學"))
    assert r.status_code == 302
    assert _activity(2)["title"] == "super 改名"


# ---- 賬號管理（super 專用） ----

def test_normal_admin_pages_403_no_change(normal_client):
    _, before = _counts()
    assert normal_client.get("/admin/admins").status_code == 403
    r = normal_client.post("/admin/admins/new", data={
        "username": "hacker", "password": "pw12345", "role": "super",
    })
    assert r.status_code == 403
    assert _counts()[1] == before


def test_super_create_normal_can_login_own_school(super_client, client_factory, login):
    r = super_client.post("/admin/admins/new", data={
        "username": "new_mpu", "password": "pw12345", "role": "normal", "school": "澳門理工大學",
    })
    assert r.status_code == 302
    row = _admin_row("new_mpu")
    assert row["role"] == "normal"
    assert row["school"] == "澳門理工大學"
    assert row["password_hash"] != "pw12345"
    c2 = client_factory()
    assert login(c2, "new_mpu", "pw12345").status_code == 302
    text = c2.get("/admin/activities").get_data(as_text=True)
    assert "校園歌手大賽" in text
    assert "人工智能與社會講座" not in text


def test_super_toggle_deactivation_immediate(super_client, client_factory, login):
    normal = client_factory()
    login(normal, "um_admin", "admin123")
    assert normal.get("/admin/activities").status_code == 200
    uid = _admin_row("um_admin")["id"]
    r = super_client.post(f"/admin/admins/{uid}/toggle")
    assert r.status_code == 302
    assert _admin_row("um_admin")["is_active"] == 0
    # 已登錄會話即時失效
    r = normal.get("/admin/activities")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/admin/login")
    # 無法再登錄
    c3 = client_factory()
    r = login(c3, "um_admin", "admin123")
    assert r.status_code == 200
    assert "賬號已停用" in r.get_data(as_text=True)
    # 重新啟用後可登錄
    super_client.post(f"/admin/admins/{uid}/toggle")
    assert _admin_row("um_admin")["is_active"] == 1
    assert login(c3, "um_admin", "admin123").status_code == 302


def test_super_reset_password(super_client, client_factory, login):
    uid = _admin_row("um_admin")["id"]
    r = super_client.post(f"/admin/admins/{uid}/reset-password", data={"password": "newpw123"})
    assert r.status_code == 302
    c2 = client_factory()
    assert login(c2, "um_admin", "newpw123").status_code == 302
    c3 = client_factory()
    r = login(c3, "um_admin", "admin123")
    assert r.status_code == 200
    assert "賬號或密碼錯誤" in r.get_data(as_text=True)


def test_super_assign_school_changes_scope(super_client, client_factory, login):
    normal = client_factory()
    login(normal, "um_admin", "admin123")
    uid = _admin_row("um_admin")["id"]
    r = super_client.post(f"/admin/admins/{uid}/school", data={"school": "澳門理工大學"})
    assert r.status_code == 302
    assert _admin_row("um_admin")["school"] == "澳門理工大學"
    text = normal.get("/admin/activities").get_data(as_text=True)
    assert "校園歌手大賽" in text
    assert "人工智能與社會講座" not in text
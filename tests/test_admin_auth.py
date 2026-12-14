"""管理員鑑權測試（任務 3.1／3.2，admin-auth spec 全場景）。"""
from campus import admins, db


def test_entry_requires_login(client):
    r = client.get("/admin")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/admin/login")


def test_login_page_renders(client):
    r = client.get("/admin/login")
    assert r.status_code == 200
    text = r.get_data(as_text=True)
    assert 'name="username"' in text
    assert 'name="password"' in text


def test_login_success(client, login):
    r = login(client, "admin", "admin123")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/admin/activities")
    with client.session_transaction() as s:
        assert s.get("admin_id")


def test_logged_in_entry_redirects_to_activities(super_client):
    r = super_client.get("/admin")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/admin/activities")


def test_login_wrong_password_no_session(client, login):
    r = login(client, "admin", "wrong-pass")
    assert r.status_code == 200
    assert "賬號或密碼錯誤" in r.get_data(as_text=True)
    with client.session_transaction() as s:
        assert "admin_id" not in s


def test_login_unknown_user_no_session(client, login):
    r = login(client, "nobody", "admin123")
    assert r.status_code == 200
    assert "賬號或密碼錯誤" in r.get_data(as_text=True)
    with client.session_transaction() as s:
        assert "admin_id" not in s


def test_login_disabled_account(client, login):
    with db._conn() as c:
        c.execute("UPDATE admins SET is_active=0 WHERE username='admin'")
    r = login(client, "admin", "admin123")
    assert r.status_code == 200
    assert "賬號已停用" in r.get_data(as_text=True)
    with client.session_transaction() as s:
        assert "admin_id" not in s


def test_unauthenticated_operation_rejected_no_change(client):
    with db._conn() as c:
        before = c.execute("SELECT COUNT(*) FROM admins").fetchone()[0]
    r = client.post("/admin/logout")
    assert r.status_code == 401
    with db._conn() as c:
        after = c.execute("SELECT COUNT(*) FROM admins").fetchone()[0]
    assert before == after


def test_logout_invalidates_session(client, login):
    login(client, "admin", "admin123")
    r = client.post("/admin/logout")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/admin/login")
    with client.session_transaction() as s:
        assert "admin_id" not in s
    assert client.get("/admin").status_code == 302


def test_authenticate_credentials():
    row = admins.authenticate("admin", "admin123")
    assert row is not None
    assert row["role"] == "super"
    assert admins.authenticate("admin", "bad") is None
    assert admins.authenticate("nobody", "admin123") is None


def test_get_by_username():
    row = admins.get_by_username("um_admin")
    assert row is not None
    assert row["school"] == "澳門大學"
    assert admins.get_by_username("nobody") is None
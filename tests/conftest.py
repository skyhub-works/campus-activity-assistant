"""共用測試 fixtures：臨時庫隔離、client、登錄 helper 與角色 client。"""
import pytest

import app as appmod
from campus import db


@pytest.fixture(autouse=True)
def _db(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB", str(tmp_path / "test.db"))
    db.init_db()


@pytest.fixture
def client():
    appmod.app.config["TESTING"] = True
    return appmod.app.test_client()


@pytest.fixture
def client_factory():
    """產生獨立會話的 client（同一測試需多個登錄身份時使用）。"""
    def _make():
        appmod.app.config["TESTING"] = True
        return appmod.app.test_client()
    return _make


@pytest.fixture
def login():
    def _login(client, username, password):
        return client.post(
            "/admin/login", data={"username": username, "password": password}
        )
    return _login


@pytest.fixture
def super_client(client, login):
    login(client, "admin", "admin123")
    return client


@pytest.fixture
def normal_client(client, login):
    login(client, "um_admin", "admin123")
    return client
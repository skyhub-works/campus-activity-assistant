"""活動管理測試（任務 5.1–5.3，activity-management spec 場景，super 視角＋前台聯動）。

normal 越權場景由 tests/test_admin_permissions.py（任務 4.1）覆蓋。
"""
import sqlite3

from campus import db


def _form(**over):
    base = {
        "title": "新測試活動", "school": "澳門大學", "date": "2026-03-01",
        "category": "學術講座", "location": "測試禮堂", "desc": "測試描述。",
    }
    base.update(over)
    return base


def _count():
    with db._conn() as c:
        return c.execute("SELECT COUNT(*) FROM activities").fetchone()[0]


def _row(aid):
    with db._conn() as c:
        c.row_factory = sqlite3.Row
        r = c.execute("SELECT * FROM activities WHERE id=?", (aid,)).fetchone()
    return dict(r) if r else None


def _new_id():
    with db._conn() as c:
        return c.execute("SELECT MAX(id) FROM activities").fetchone()[0]


def test_create_success_default_draft_with_created_at(super_client):
    r = super_client.post("/admin/activities/new", data=_form())
    assert r.status_code == 302
    row = _row(_new_id())
    assert row["title"] == "新測試活動"
    assert row["status"] == "draft"
    assert row["created_at"]
    assert "新測試活動" in super_client.get("/admin/activities").get_data(as_text=True)


def test_create_missing_required_rejected(super_client):
    before = _count()
    for field in ("title", "school", "date", "category"):
        data = _form()
        data.pop(field)
        r = super_client.post("/admin/activities/new", data=data)
        assert r.status_code == 200
        assert "必填" in r.get_data(as_text=True)
    assert _count() == before


def test_edit_saves_and_front_syncs(super_client):
    r = super_client.post("/admin/activities/1/edit", data=_form(title="改名後講座"))
    assert r.status_code == 302
    assert _row(1)["title"] == "改名後講座"
    assert "改名後講座" in super_client.get("/admin/activities").get_data(as_text=True)
    # seed 1 為 published，前台詳情即時顯示新名稱
    assert "改名後講座" in super_client.get("/activity/1").get_data(as_text=True)


def test_delete_removes_and_front_404(super_client):
    r = super_client.post("/admin/activities/1/delete")
    assert r.status_code == 302
    assert _row(1) is None
    assert "人工智能與社會講座" not in super_client.get("/admin/activities").get_data(as_text=True)
    assert super_client.get("/activity/1").status_code == 404


def test_publish_makes_front_visible(super_client):
    super_client.post("/admin/activities/new", data=_form(title="待發布活動"))
    aid = _new_id()
    assert super_client.get(f"/activity/{aid}").status_code == 404  # draft 前台不可見
    r = super_client.post(f"/admin/activities/{aid}/publish")
    assert r.status_code == 302
    assert _row(aid)["status"] == "published"
    assert super_client.get(f"/activity/{aid}").status_code == 200
    assert "待發布活動" in super_client.get("/").get_data(as_text=True)


def test_unpublish_hides_from_front(super_client):
    r = super_client.post("/admin/activities/1/unpublish")
    assert r.status_code == 302
    assert _row(1)["status"] == "draft"
    assert super_client.get("/activity/1").status_code == 404
    assert "人工智能與社會講座" not in super_client.get("/").get_data(as_text=True)


def test_set_status_cancelled_and_ended_hide_front(super_client):
    for status in ("cancelled", "ended"):
        super_client.post("/admin/activities/1/status", data={"status": "published"})
        r = super_client.post("/admin/activities/1/status", data={"status": status})
        assert r.status_code == 302
        assert _row(1)["status"] == status
        assert super_client.get("/activity/1").status_code == 404
        assert "人工智能與社會講座" not in super_client.get("/").get_data(as_text=True)


def test_invalid_status_400_no_change(super_client):
    r = super_client.post("/admin/activities/1/status", data={"status": "bogus"})
    assert r.status_code == 400
    assert _row(1)["status"] == "published"


def test_list_five_columns(super_client):
    text = super_client.get("/admin/activities").get_data(as_text=True)
    for header in ("活動名稱", "舉辦學校", "活動時間", "當前狀態", "創建時間"):
        assert header in text
    assert "人工智能與社會講座" in text
    assert "澳門大學" in text
    assert "2026-01-10" in text
    assert _row(1)["created_at"] in text


def test_delete_requires_confirm_in_ui(super_client):
    text = super_client.get("/admin/activities").get_data(as_text=True)
    assert "confirm(" in text
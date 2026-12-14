"""集成審查修復回歸測試（任務 7.1–7.4，Verify 第 1 輪失敗項）。

7.1 刪除確認框存儲型 XSS；7.2 capacity 服務端校驗；
7.3 registered 創建注入；7.4 school/category 白名單。
"""
import json
import sqlite3
from html.parser import HTMLParser

from campus import db


def _form(**over):
    base = {
        "title": "修復回歸活動", "school": "澳門大學", "date": "2026-03-01",
        "category": "學術講座",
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


# ---- 7.1 CRITICAL：刪除確認框內聯 JS 插值 XSS（DOM 級斷言） ----

class _DeleteFormParser(HTMLParser):
    """收集刪除 form（action 以 /delete 結尾）的完整屬性。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.forms = []

    def handle_starttag(self, tag, attrs):
        if tag == "form":
            d = dict(attrs)
            if (d.get("action") or "").endswith("/delete"):
                self.forms.append(d)


def _delete_forms(html):
    p = _DeleteFormParser()
    p.feed(html)
    return p.forms


def _assert_confirm_intact(form, title):
    # form 不得被注入額外事件屬性（雙引號截斷屬性的攻擊路徑）
    assert set(form) <= {"method", "action", "class", "onsubmit"}
    onsubmit = form["onsubmit"]
    assert onsubmit.startswith('return confirm("')
    assert onsubmit.endswith('");')
    # confirm 參數為完整 JSON 字符串字面量，解碼後含原標題（payload 留在字符串內）
    msg = json.loads(onsubmit[len("return confirm("):-len(");")])
    assert title in msg
    assert "確認刪除活動「" in msg and "刪除後不可恢復" in msg


def test_delete_confirm_single_quote_payload_no_js_breakout(super_client):
    title = "x');alert(1);//"
    r = super_client.post("/admin/activities/new", data=_form(title=title))
    assert r.status_code == 302
    forms = _delete_forms(super_client.get("/admin/activities").get_data(as_text=True))
    assert forms
    for f in forms:
        assert set(f) <= {"method", "action", "class", "onsubmit"}
        assert f["onsubmit"].startswith('return confirm("') and f["onsubmit"].endswith('");')
    target = [f for f in forms if title in json.loads(f["onsubmit"][len("return confirm("):-len(");")])]
    assert len(target) == 1
    _assert_confirm_intact(target[0], title)


def test_delete_confirm_double_quote_payload_no_attr_injection(super_client):
    title = 'x"y" onmouseover=alert(1) z="'
    r = super_client.post("/admin/activities/new", data=_form(title=title))
    assert r.status_code == 302
    forms = _delete_forms(super_client.get("/admin/activities").get_data(as_text=True))
    assert forms
    matched = [f for f in forms if "onmouseover" in f]
    assert not matched  # 不得注入事件處理器屬性
    target = [f for f in forms if title in json.loads(f["onsubmit"][len("return confirm("):-len(");")])]
    assert len(target) == 1
    _assert_confirm_intact(target[0], title)


def test_delete_confirm_normal_titles_still_work(super_client):
    forms = _delete_forms(super_client.get("/admin/activities").get_data(as_text=True))
    assert len(forms) == 9  # 種子活動全量，確認框功能完整
    for f in forms:
        onsubmit = f["onsubmit"]
        assert onsubmit.startswith('return confirm("') and onsubmit.endswith('");')
        msg = json.loads(onsubmit[len("return confirm("):-len(");")])
        assert "確認刪除活動「" in msg and "刪除後不可恢復" in msg


# ---- 7.2 IMPORTANT：capacity 服務端非負整數校驗 ----

def test_create_capacity_non_numeric_rejected(super_client):
    before = _count()
    r = super_client.post("/admin/activities/new", data=_form(capacity="abc"))
    assert r.status_code == 200
    assert "名額" in r.get_data(as_text=True)
    assert _count() == before


def test_create_capacity_negative_rejected(super_client):
    before = _count()
    r = super_client.post("/admin/activities/new", data=_form(capacity="-5"))
    assert r.status_code == 200
    assert "名額" in r.get_data(as_text=True)
    assert _count() == before


def test_edit_capacity_invalid_rejected_db_unchanged(super_client):
    original = _row(1)["capacity"]
    r = super_client.post("/admin/activities/1/edit", data=_form(capacity="abc"))
    assert r.status_code == 200
    assert "名額" in r.get_data(as_text=True)
    assert _row(1)["capacity"] == original


def test_create_capacity_unicode_digits_rejected(super_client):
    before = _count()
    for bad in ("²", "５０", "٥"):
        r = super_client.post("/admin/activities/new", data=_form(capacity=bad))
        assert r.status_code == 200
        assert "名額" in r.get_data(as_text=True)
    assert _count() == before


def test_create_capacity_valid_saved_as_integer(super_client):
    r = super_client.post("/admin/activities/new", data=_form(capacity="50"))
    assert r.status_code == 302
    row = _row(_new_id())
    assert row["capacity"] == 50
    with db._conn() as c:
        t = c.execute(
            "SELECT typeof(capacity) FROM activities WHERE id=?", (_new_id(),)
        ).fetchone()[0]
    assert t == "integer"


# ---- 7.3 MINOR：創建時 registered 不由表單變更 ----

def test_create_registered_injection_forced_zero(super_client):
    r = super_client.post("/admin/activities/new", data=_form(registered="99999"))
    assert r.status_code == 302
    assert _row(_new_id())["registered"] == 0


# ---- 7.4 MINOR：school/category 白名單（所有角色） ----

def test_create_invalid_school_rejected(super_client):
    before = _count()
    r = super_client.post("/admin/activities/new", data=_form(school="不存在學校"))
    assert r.status_code == 200
    assert "學校" in r.get_data(as_text=True)
    assert _count() == before


def test_create_invalid_category_rejected(super_client):
    before = _count()
    r = super_client.post("/admin/activities/new", data=_form(category="不存在類型"))
    assert r.status_code == 200
    assert "類型" in r.get_data(as_text=True)
    assert _count() == before


def test_edit_invalid_school_rejected_db_unchanged(super_client):
    original = _row(1)["school"]
    r = super_client.post("/admin/activities/1/edit", data=_form(school="不存在學校"))
    assert r.status_code == 200
    assert _row(1)["school"] == original


def test_edit_invalid_category_rejected_db_unchanged(super_client):
    original = _row(1)["category"]
    r = super_client.post("/admin/activities/1/edit", data=_form(category="不存在類型"))
    assert r.status_code == 200
    assert _row(1)["category"] == original
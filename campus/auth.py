"""後台鑑權：當前管理員按請求重載＋login_required 裝飾器。"""
from functools import wraps

from flask import abort, g, redirect, request, session, url_for

from campus import admins


def current_admin():
    """按 session.admin_id 每請求從 DB 重載賬號並校驗 is_active（停用即時生效）。"""
    if "admin" not in g:
        admin_id = session.get("admin_id")
        row = admins.get_by_id(admin_id) if admin_id else None
        if row is not None and not row["is_active"]:
            row = None
        g.admin = row
    return g.admin


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if current_admin() is None:
            if request.method == "GET":
                return redirect(url_for("admin.login"))
            abort(401)
        return f(*args, **kwargs)
    return wrapper


def super_required(f):
    """賬號管理專用：normal 返回 403。"""
    @wraps(f)
    @login_required
    def wrapper(*args, **kwargs):
        if current_admin()["role"] != "super":
            abort(403)
        return f(*args, **kwargs)
    return wrapper


def can_manage(admin, activity):
    """資源歸屬檢查：super 放行；normal 僅本校。"""
    if admin["role"] == "super":
        return True
    return activity["school"] == admin["school"]
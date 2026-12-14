from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from campus import admins, models
from campus.auth import can_manage, current_admin, login_required, super_required

bp = Blueprint("admin", __name__, template_folder="templates", url_prefix="/admin")


@bp.context_processor
def inject_current_admin():
    return {"current_admin": current_admin()}


@bp.route("")
@bp.route("/")
@login_required
def entry():
    return redirect(url_for("admin.activities"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        row = admins.authenticate(username, password)
        if row is None:
            flash("賬號或密碼錯誤")
        elif not row["is_active"]:
            flash("賬號已停用")
        else:
            session.clear()  # 防會話固定
            session["admin_id"] = row["id"]
            return redirect(url_for("admin.activities"))
    return render_template("login.html")


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    return redirect(url_for("admin.login"))


# ---- 活動管理 ----

def _missing_required(form):
    labels = {"title": "活動名稱", "school": "舉辦學校", "date": "活動時間", "category": "類型"}
    return [labels[f] for f in models.REQUIRED_FIELDS if not (form.get(f) or "").strip()]


def _invalid_fields(form):
    """服務端校驗（所有角色）：school/category 白名單＋capacity 非負整數。"""
    errors = []
    if form.get("school") and form["school"] not in models.SCHOOLS:
        errors.append("舉辦學校非法")
    if form.get("category") and form["category"] not in models.CATEGORIES:
        errors.append("類型非法")
    raw = (form.get("capacity") or "0").strip()
    if not (raw.isascii() and raw.isdigit()):  # isdigit 單獨會放行 Unicode 數字（²/全形）
        errors.append("名額必須為非負整數")
    return errors


def _form_problems(form):
    problems = []
    missing = _missing_required(form)
    if missing:
        problems.append("必填欄位缺失：" + "、".join(missing))
    problems += _invalid_fields(form)
    return problems


def _get_or_404(aid):
    a = models.admin_get_activity(aid)
    if a is None:
        abort(404)
    return a


def _guard_activity(aid):
    """所有活動寫路由統一先經歸屬檢查：normal 他校 403。"""
    a = _get_or_404(aid)
    if not can_manage(current_admin(), a):
        abort(403)
    return a


@bp.route("/activities")
@login_required
def activities():
    admin = current_admin()
    school = None if admin["role"] == "super" else admin["school"]
    rows = models.admin_query_activities(school=school)
    return render_template(
        "activities.html", rows=rows,
        status_labels=models.STATUS_LABELS, statuses=models.STATUSES,
    )


@bp.route("/activities/new", methods=["GET", "POST"])
@login_required
def activity_new():
    if request.method == "POST":
        problems = _form_problems(request.form)
        if problems:
            for p in problems:
                flash(p)
        else:
            admin = current_admin()
            if admin["role"] == "normal" and request.form.get("school") != admin["school"]:
                abort(403)  # normal 創建強制本校
            models.create_activity(request.form)
            flash("活動已創建（草稿）")
            return redirect(url_for("admin.activities"))
    return render_template(
        "activity_form.html", activity=request.form if request.method == "POST" else None,
        schools=models.SCHOOLS, categories=models.CATEGORIES,
    )


@bp.route("/activities/<int:aid>/edit", methods=["GET", "POST"])
@login_required
def activity_edit(aid):
    a = _guard_activity(aid)
    if request.method == "POST":
        problems = _form_problems(request.form)
        if problems:
            for p in problems:
                flash(p)
            return render_template(
                "activity_form.html", activity=dict(a, **request.form.to_dict()),
                schools=models.SCHOOLS, categories=models.CATEGORIES,
            )
        admin = current_admin()
        if admin["role"] == "normal" and request.form.get("school") != admin["school"]:
            abort(403)  # normal 不得將活動改歸他校
        models.update_activity(aid, request.form)
        flash("活動已保存")
        return redirect(url_for("admin.activities"))
    return render_template(
        "activity_form.html", activity=a,
        schools=models.SCHOOLS, categories=models.CATEGORIES,
    )


@bp.route("/activities/<int:aid>/delete", methods=["POST"])
@login_required
def activity_delete(aid):
    _guard_activity(aid)
    models.delete_activity(aid)
    flash("活動已刪除")
    return redirect(url_for("admin.activities"))


@bp.route("/activities/<int:aid>/publish", methods=["POST"])
@login_required
def activity_publish(aid):
    _guard_activity(aid)
    models.set_status(aid, "published")
    flash("活動已發布")
    return redirect(url_for("admin.activities"))


@bp.route("/activities/<int:aid>/unpublish", methods=["POST"])
@login_required
def activity_unpublish(aid):
    _guard_activity(aid)
    models.set_status(aid, "draft")
    flash("活動已取消發布（轉回草稿）")
    return redirect(url_for("admin.activities"))


@bp.route("/activities/<int:aid>/status", methods=["POST"])
@login_required
def activity_status(aid):
    _guard_activity(aid)
    status = request.form.get("status")
    if status not in models.STATUSES:
        abort(400)
    models.set_status(aid, status)
    flash("狀態已更新為「" + models.STATUS_LABELS[status] + "」")
    return redirect(url_for("admin.activities"))


# ---- 賬號管理（super 專用） ----

@bp.route("/admins")
@super_required
def admin_list():
    return render_template(
        "admins.html", admins=admins.list_admins(), schools=models.SCHOOLS,
    )


@bp.route("/admins/new", methods=["POST"])
@super_required
def admin_new():
    username = (request.form.get("username") or "").strip()
    password = request.form.get("password") or ""
    role = request.form.get("role")
    school = request.form.get("school") or None
    if not username or not password:
        flash("賬號與密碼為必填")
    elif role not in ("super", "normal"):
        flash("角色非法")
    elif role == "normal" and school not in models.SCHOOLS:
        flash("normal 賬號必須指派有效學校")
    elif admins.get_by_username(username) is not None:
        flash("賬號已存在")
    else:
        admins.create_admin(username, password, role, school if role == "normal" else None)
        flash("賬號已創建")
    return redirect(url_for("admin.admin_list"))


def _target_admin_or_404(admin_id):
    row = admins.get_by_id(admin_id)
    if row is None:
        abort(404)
    return row


@bp.route("/admins/<int:admin_id>/toggle", methods=["POST"])
@super_required
def admin_toggle(admin_id):
    row = _target_admin_or_404(admin_id)
    if row["id"] == current_admin()["id"]:
        flash("不能停用自己的賬號")
    else:
        admins.set_active(admin_id, not row["is_active"])
        flash("賬號已" + ("停用" if row["is_active"] else "啟用"))
    return redirect(url_for("admin.admin_list"))


@bp.route("/admins/<int:admin_id>/reset-password", methods=["POST"])
@super_required
def admin_reset_password(admin_id):
    _target_admin_or_404(admin_id)
    password = request.form.get("password") or ""
    if not password:
        flash("新密碼為必填")
    else:
        admins.reset_password(admin_id, password)
        flash("密碼已重置")
    return redirect(url_for("admin.admin_list"))


@bp.route("/admins/<int:admin_id>/school", methods=["POST"])
@super_required
def admin_school(admin_id):
    row = _target_admin_or_404(admin_id)
    school = request.form.get("school")
    if row["role"] != "normal":
        flash("僅 normal 賬號需指派學校")
    elif school not in models.SCHOOLS:
        flash("學校非法")
    else:
        admins.set_school(admin_id, school)
        flash("負責學校已更新")
    return redirect(url_for("admin.admin_list"))
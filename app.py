from flask import Flask, render_template, request, abort

import models

app = Flask(__name__)
models.init_db()

CAT_IMG = {
    "學術講座": "lecture",
    "文藝演出": "concert",
    "體育賽事": "sports",
    "就業招聘": "career",
    "社團活動": "robotics",
}


@app.route("/")
def index():
    q = request.args.get("q") or None
    school = request.args.get("school") or None
    category = request.args.get("category") or None
    rows = models.query_activities(q=q, school=school, category=category)
    return render_template(
        "index.html",
        rows=rows,
        schools=models.SCHOOLS,
        categories=models.CATEGORIES,
        cat_img=CAT_IMG,
        total=len(rows),
        q=q or "",
        school=school or "",
        category=category or "",
    )


@app.route("/activity/<int:aid>")
def detail(aid):
    row = models.get_activity(aid)
    if not row:
        abort(404)
    related = [r for r in models.query_activities(category=row[4]) if r[0] != aid][:3]
    return render_template("detail.html", a=row, img=CAT_IMG.get(row[4], "hero"), related=related, cat_img=CAT_IMG)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
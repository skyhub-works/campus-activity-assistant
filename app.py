from flask import Flask, render_template, request, abort

import models

app = Flask(__name__)
models.init_db()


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
        q=q or "",
        school=school or "",
        category=category or "",
    )


@app.route("/activity/<int:aid>")
def detail(aid):
    row = models.get_activity(aid)
    if not row:
        abort(404)
    return render_template("detail.html", a=row)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
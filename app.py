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
        total=len(rows),
        q=q or "",
        school=school or "",
        category=category or "",
    )


@app.route("/activity/<int:aid>")
def detail(aid):
    r = models.get_activity(aid)
    if not r:
        abort(404)
    a = {
        "id": r[0], "school": r[1], "title": r[2], "date": r[3], "category": r[4],
        "location": r[5], "desc": r[6], "status": r[7], "image": r[8], "organizer": r[9],
        "contact": r[10], "capacity": r[11], "registered": r[12], "fee": r[13],
        "deadline": r[14], "tags": r[15].split("|"), "agenda": r[16].split("|"),
        "longdesc": r[17].split("\n"),
    }
    related = [x for x in models.query_activities(category=a["category"]) if x[0] != aid][:3]
    return render_template("detail.html", a=a, related=related)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
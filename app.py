from flask import Flask, abort, render_template, request, url_for

from epu import epu
from ukh import ukh
from salahaddin import salahaddin
from translations import SORANI

app = Flask(__name__)


universities = [epu, salahaddin, ukh]


def is_sorani():
    return request.args.get("lang") == "ckb"


@app.template_filter("translate")
def translate(value):
    return SORANI.get(value, value) if is_sorani() else value


@app.url_defaults
def keep_language(endpoint, values):
    if endpoint != "static" and is_sorani():
        values.setdefault("lang", "ckb")


@app.context_processor
def language_context():
    options = {"q": request.args["q"]} if "q" in request.args else {}
    options["lang"] = "en" if is_sorani() else "ckb"
    return dict(t=translate, rtl=is_sorani(), nav_universities=universities, language_url=url_for(
        request.endpoint or "home", **(options | (request.view_args or {}))))


@app.errorhandler(404)
def not_found(error):
    return render_template("not_found.html"), 404


@app.route("/")
@app.route("/preview/open-atlas", endpoint="open_atlas_preview")
def home():
    search_query = request.args.get("q", "").strip()

    search_term = search_query.casefold()
    filtered_universities = [
        university for university in universities
        if search_term in university["name"].casefold()
        or search_term in SORANI.get(university["name"], "").casefold()
        or search_term == university.get("short_name", "").casefold()
    ]

    return render_template(
        "index.html",
        universities=filtered_universities,
        search_query=search_query
    )


@app.route("/university/<university_id>")
def university_detail(university_id):
    university = next(
        (u for u in universities if u["id"] == university_id),
        None
    )

    if university is None:
        abort(404)

    department_count = sum(len(college["departments"]) for college in university["colleges"])
    return render_template(
        "university.html", university=university, department_count=department_count
    )


@app.route("/college/<college_id>")
def college_detail(college_id):
    match = next(
        (
            (university, college)
            for university in universities
            for college in university["colleges"]
            if college["id"] == college_id
        ),
        None
    )

    if match is None:
        abort(404)

    university, college = match
    search_query = request.args.get("q", "").strip()
    search_words = search_query.casefold().split()
    departments = [
        department for department in college["departments"]
        if all(word in (department["name"] + " " + SORANI.get(department["name"], "")).casefold() for word in search_words)
    ]
    return render_template(
        "college.html",
        university=university,
        college=college,
        departments=departments,
        search_query=search_query,
    )


@app.route("/department/<department_id>")
def department_detail(department_id):
    match = next(
        (
            (university, college, department)
            for university in universities
            for college in university["colleges"]
            for department in college["departments"]
            if department["id"] == department_id
        ),
        None
    )

    if match is None:
        abort(404)

    university, college, department = match

    return render_template(
        "department.html",
        university=university,
        college=college,
        department=department
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

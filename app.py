from flask import Flask, abort, render_template, request, url_for

from epu import epu
from ukh import ukh
from salahaddin import salahaddin
from translations import SORANI
from subject_intros import SUBJECT_INTROS
from study_data import load_guides

app = Flask(__name__)


universities = [epu, salahaddin, ukh]
major_directory = {
    department["id"]: (university, college, department)
    for university in universities
    for college in university["colleges"]
    for department in college["departments"]
}
major_suggestions = [
    (department["name"], SORANI.get(department["name"], department["name"]), university["id"])
    for university, _, department in major_directory.values()
]
semester_guides = load_guides("semesters")
year_courses = load_guides("year_courses")
course_ranges = load_guides("course_ranges")
course_notes = load_guides("course_notes")
for entry in load_guides("course_explanations"):
    for title in entry["titles"]:
        course_notes.setdefault(title, entry["note"])
work_examples = {
    name: example
    for example in load_guides("work_examples")
    for name in example["departments"]
}
sorani_course_names = {
    course[0]: course[1]
    for university in universities
    for college in university["colleges"]
    for department in college["departments"]
    for course in department["study_guide"]["courses"]
}


def is_sorani():
    return request.args.get("lang") == "ckb"


@app.template_filter("translate")
def translate(value):
    return SORANI.get(value, value) if is_sorani() else value


def unit_intro(unit):
    if unit.get("summary"):
        return translate(unit["summary"])
    english, sorani = SUBJECT_INTROS.get(unit["name"], ("", ""))
    return sorani if is_sorani() else english


def semester_rows(department, college):
    """Show the whole study path, preserving gaps in the published course lists."""
    key = department["id"]
    published = {term["number"]: term for term in semester_guides.get(key, [])}
    first, last = 1, 8
    if department.get("awards") == ("Technical diploma",) or college["id"] == "soran-technical-institute":
        last = 4
    if key in ("ukh-dentistry", "ukh-law", "ukh-pharmacy", "ukh-architectural-engineering",
               "sue-college-of-veterinary-medicine-veterinary-medicine",
               "sue-college-of-engineering-architectural-engineering"):
        last = 10
    elif key == "ukh-mbbs-pre-clinical":
        last = 6
    elif key == "ukh-mbbs-clinical":
        first, last = 7, 12
    elif key == "ukh-medical-education":
        last = 4
    last = max([last, 2 * len(year_courses.get(key, [])), *published])
    return [published.get(n, {"number": n, "courses": []}) for n in range(first, last + 1)]


@app.url_defaults
def keep_language(endpoint, values):
    if endpoint != "static" and is_sorani():
        values.setdefault("lang", "ckb")


@app.context_processor
def language_context():
    options = {key: request.args[key] for key in ("q", "major", "campus", "page", "browse") if key in request.args}
    if request.args.getlist("compare"):
        options["compare"] = request.args.getlist("compare")
    if any(key in options for key in ("major", "campus", "page", "compare", "browse")):
        options["_anchor"] = "find-a-major"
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
        search_query=search_query,
        **major_finder()
    )


def major_finder():
    query = request.args.get("major", "").strip()
    campus = request.args.get("campus", "")
    if campus not in {university["id"] for university in universities}:
        campus = ""

    words = query.casefold().split()
    results = []
    for university, college, department in major_directory.values():
        if campus and university["id"] != campus:
            continue
        names = (department["name"], college["name"], university["name"], college["location"])
        searchable = " ".join((*names, *(SORANI.get(name, "") for name in names), university["short_name"]))
        if all(word in searchable.casefold() for word in words):
            results.append((university, college, department))
    def relevance(entry):
        university, _, department = entry
        name = department["name"]
        names = (name.casefold(), SORANI.get(name, name).casefold())
        term = query.casefold()
        rank = 0 if term in names else 1 if any(value.startswith(term) for value in names) else 2
        return rank, translate(name).casefold(), university["short_name"]

    results.sort(key=relevance)

    selection = list(dict.fromkeys(key for key in request.args.getlist("compare") if key in major_directory))[:2]
    page_size = 3
    pages = max(1, (len(results) + page_size - 1) // page_size)
    page = min(max(request.args.get("page", 1, type=int), 1), pages)
    start = (page - 1) * page_size

    def finder_url(anchor="find-a-major", **changes):
        options = dict(q=request.args.get("q", ""), major=query, campus=campus, page=page,
                       compare=selection, browse=request.args.get("browse"))
        options.update(changes)
        return url_for(request.endpoint, _anchor=anchor, **{key: value for key, value in options.items() if value})

    return dict(
        major_query=query, major_campus=campus, major_results=results[start:start + page_size],
        major_count=len(results), major_page=page, major_pages=pages, finder_url=finder_url,
        major_first=start + 1, major_last=min(start + page_size, len(results)),
        major_suggestions=major_suggestions,
        major_selection=selection,
        major_comparison=[(*major_directory[key], department_careers(major_directory[key][2])) for key in selection],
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
        intro=unit_intro(college),
        university=university,
        college=college,
        departments=departments,
        search_query=search_query,
    )


def department_careers(department):
    work = work_examples.get(department["name"])
    if not work:
        return []
    specialist_roles = work.get("specialties", {}).get(department["name"], [])
    return (specialist_roles + work["careers"])[:5]


@app.route("/saved-majors")
def saved_majors():
    programs = {
        key: {
            "name": translate(department["name"]),
            "university": translate(university["name"]),
            "college": translate(college["name"]),
            "location": translate(college["location"]),
            "url": url_for("department_detail", department_id=key),
        }
        for key, (university, college, department) in major_directory.items()
    }
    return render_template("saved_majors.html", saved_directory=programs)


@app.route("/department/<department_id>")
def department_detail(department_id):
    match = major_directory.get(department_id)
    if match is None:
        abort(404)

    university, college, department = match

    return render_template(
        "department.html",
        intro=unit_intro(department),
        university=university,
        college=college,
        department=department,
        semesters=semester_rows(department, college),
        years=year_courses.get(department_id, []),
        ranges=course_ranges.get(department_id, []),
        work=work_examples.get(department["name"]),
        careers=department_careers(department),
        course_notes=course_notes,
        course_names=sorani_course_names,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

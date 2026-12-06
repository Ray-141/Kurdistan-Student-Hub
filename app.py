import re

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


def normalize_major_term(text):
    text = text.casefold().replace("ك", "ک").replace("ي", "ی")
    return re.sub(r"[\W_]+", " ", text).strip()


def within_one_edit(first, second):
    """Match a missing, extra, replaced, or swapped letter in a program name."""
    if abs(len(first) - len(second)) > 1:
        return False
    if len(first) > len(second):
        first, second = second, first
    mismatch = next((i for i, (left, right) in enumerate(zip(first, second)) if left != right), len(first))
    if len(first) < len(second):
        return first[mismatch:] == second[mismatch + 1:]
    if first[mismatch + 1:] == second[mismatch + 1:]:
        return True
    return (first[mismatch:mismatch + 2] == second[mismatch:mismatch + 2][::-1]
            and first[mismatch + 2:] == second[mismatch + 2:])


major_abbreviation_groups = (
    (("it", "i.t.", "ئای تی", "ئایتی"), (
        "Information Technology", "Computer Science and Information Technology",
        "Information Systems Engineering", "Management Information Systems",
    )),
    (("cs", "c.s.", "سی ئێس", "سی ئیس"), ("Computer Science", "Computer Science and Information Technology")),
)
major_abbreviations = {
    normalize_major_term(abbreviation): {name: rank for rank, name in enumerate(programs)}
    for abbreviations, programs in major_abbreviation_groups
    for abbreviation in abbreviations
}


major_interest_lookup = {}
for interest in load_guides("major_interests"):
    english, sorani, aliases = interest["en"], interest["ckb"], interest["aliases"]
    department_ranks = {name: index for index, name in enumerate(interest["departments"])}
    for phrase in (english, sorani, *aliases):
        major_interest_lookup[normalize_major_term(phrase)] = department_ranks
    campuses = {
        university["id"] for university, _, department in major_directory.values()
        if department["name"] in department_ranks
    }
    major_suggestions.extend((english, sorani, campus, aliases) for campus in sorted(campuses))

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
    term = normalize_major_term(query)
    interest = major_interest_lookup.get(term)
    ranks = interest if interest is not None else major_abbreviations.get(term)
    campus = request.args.get("campus", "")
    if campus not in {university["id"] for university in universities}:
        campus = ""

    available = [entry for entry in major_directory.values() if not campus or entry[0]["id"] == campus]
    folded_query = query.casefold()
    words = folded_query.split()
    results = []
    for university, college, department in available:
        if ranks is not None:
            if department["name"] in ranks:
                results.append((university, college, department))
            continue
        names = (department["name"], college["name"], university["name"], college["location"])
        searchable = " ".join((*names, *(SORANI.get(name, "") for name in names), university["short_name"]))
        if all(word in searchable.casefold() for word in words):
            results.append((university, college, department))

    if not results and ranks is None and len(term) >= 4:
        for entry in available:
            name = entry[2]["name"]
            if any(within_one_edit(term, normalize_major_term(label)) for label in (name, SORANI.get(name, name))):
                results.append(entry)

    def relevance(entry):
        university, _, department = entry
        name = department["name"]
        names = (name.casefold(), SORANI.get(name, name).casefold())
        rank = 0 if folded_query in names else 1 if any(value.startswith(folded_query) for value in names) else 2
        return rank, translate(name).casefold(), university["short_name"]

    if ranks is None:
        results.sort(key=relevance)
    else:
        results.sort(key=lambda entry: (ranks[entry[2]["name"]], entry[0]["short_name"]))
    if interest is not None:
        first_by_department = {}
        for _, _, department in results:
            first_by_department.setdefault(department["name"], department["id"])
        results.sort(key=lambda entry: entry[2]["id"] != first_by_department[entry[2]["name"]])

    selection = list(dict.fromkeys(key for key in request.args.getlist("compare") if key in major_directory))[:2]
    page_size = 3
    pages = max(1, (len(results) + page_size - 1) // page_size)
    page = min(max(request.args.get("page", 1, type=int), 1), pages)
    start = (page - 1) * page_size
    visible_results = results[start:start + page_size]
    activities = {
        department["id"]: work_examples[department["name"]]["ckb" if is_sorani() else "en"][1]
        for _, _, department in visible_results
        if interest is not None and department["name"] in work_examples
    }

    def finder_url(anchor="find-a-major", **changes):
        options = dict(q=request.args.get("q", ""), major=query, campus=campus, page=page,
                       compare=selection, browse=request.args.get("browse"))
        options.update(changes)
        return url_for(request.endpoint, _anchor=anchor, **{key: value for key, value in options.items() if value})

    return dict(
        major_query=query, major_campus=campus, major_results=visible_results,
        major_activities=activities,
        major_count=len(results), major_page=page, major_pages=pages, finder_url=finder_url,
        major_first=start + 1, major_last=min(start + page_size, len(results)),
        major_suggestions=major_suggestions, major_abbreviations=major_abbreviations,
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

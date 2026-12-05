"""Academic units from UKH's four official school directories."""

from study_data import load_guides

ROOT = "https://www.ukh.edu.krd/"
STUDY_GUIDES = load_guides("ukh")
SCHOOLS = {
    "Medicine": ("MBBS Clinical", "MBBS Pre-Clinical", "Medical Education", "Dentistry", "Pharmacy"),
    "Management and Economics": ("Business and Management", "Economics and Finance"),
    "Science and Engineering": (
        "Computer Science", "Computer Engineering", "Natural Resources Engineering and Management",
        "Architectural Engineering", "Civil Engineering",
    ),
    "Social Sciences": ("Politics and International Relations", "Law", "English Language"),
}

ukh = {
    "id": "university-of-kurdistan-hewler",
    "name": "University of Kurdistan Hewlêr",
    "short_name": "UKH",
    "location": "Erbil, Kurdistan Region, Iraq",
    "summary": "A public, English-medium university founded in Erbil in 2006.",
    "official_url": ROOT,
    "programs_url": ROOT + "programs/",
    "registration_url": "https://admission.ukh.edu.krd/",
    "colleges": [],
}

for subject, departments in SCHOOLS.items():
    name = "School of " + subject
    slug = name.lower().replace(" ", "-")
    programs = []
    for title in departments:
        department_id = "ukh-" + title.lower().replace(" ", "-")
        programs.append({"id": department_id, "name": title, "study_guide": STUDY_GUIDES.get(department_id)})
    ukh["colleges"].append({
        "id": "ukh-" + slug, "name": name, "kind": "School", "location": "Erbil",
        "sources": [("Official school directory", ROOT + "schools/" + slug + "/")],
        "departments": programs,
    })

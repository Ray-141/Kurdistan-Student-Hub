"""Academic units from UKH's four official school directories."""

ROOT = "https://www.ukh.edu.krd/"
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
    ukh["colleges"].append({
        "id": "ukh-" + slug, "name": name, "kind": "School", "location": "Erbil",
        "sources": [("Official school directory", ROOT + "schools/" + slug + "/")],
        "departments": [
            {"id": "ukh-" + title.lower().replace(" ", "-"), "name": title}
            for title in departments
        ],
    })

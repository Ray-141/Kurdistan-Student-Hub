"""College names from Salahaddin University–Erbil's official admissions directory."""

import re

from study_data import load_guides

DEPARTMENT_GUIDES = load_guides("salahaddin")
ADMISSIONS = "https://su.edu.krd/qa/accreditation/student-admission"
COLLEGES = {
    "College of Science": "کۆلێژی زانست",
    "College of Engineering": "کۆلێژی ئەندازیاری",
    "College of Agricultural Engineering Sciences": "کۆلێژی زانستەکانی ئەندازیاریی کشتوکاڵ",
    "College of Education": "کۆلێژی پەروەردە",
    "College of Administration and Economics": "کۆلێژی کارگێڕی و ئابووری",
    "College of Law": "کۆلێژی یاسا",
    "College of Basic Education": "کۆلێژی پەروەردەی بنەڕەتی",
    "College of Political Science": "کۆلێژی زانستە سیاسییەکان",
    "College of Arts": "کۆلێژی ئەدەبیات",
    "College of Languages": "کۆلێژی زمانەکان",
    "College of Islamic Sciences": "کۆلێژی زانستە ئیسلامییەکان",
    "College of Education, Shaqlawa": "کۆلێژی پەروەردەی شەقڵاوە",
    "College of Education, Makhmour": "کۆلێژی پەروەردەی مەخموور",
    "College of Fine Arts": "کۆلێژی هونەرە جوانەکان",
    "College of Physical Education and Sport Sciences": "کۆلێژی پەروەردەی جەستەیی و زانستەکانی وەرزش",
    "College of Veterinary Medicine": "کۆلێژی پزیشکیی ئاژەڵ",
    "College of Computer Science and Informatics": "کۆلێژی زانستی کۆمپیوتەر و زانیاری",
}

salahaddin = {
    "id": "salahaddin-university-erbil",
    "name": "Salahaddin University–Erbil",
    "short_name": "SUE",
    "location": "Erbil, Kurdistan Region, Iraq",
    "summary": "A public university in Erbil with 17 colleges across the arts, sciences and professional disciplines.",
    "official_url": "https://su.edu.krd/",
    "programs_url": ADMISSIONS,
    "registration_url": ADMISSIONS,
    "colleges": [
        {
            "id": "sue-" + name.lower().replace(",", "").replace(" ", "-"),
            "name": name, "kind": "College",
            "location": {"College of Education, Shaqlawa": "Shaqlawa", "College of Education, Makhmour": "Makhmour"}.get(name, "Erbil"),
            "sources": [("University admissions guide", ADMISSIONS)],
            "departments": [
                {
                    "id": "sue-" + re.sub(r"[^a-z0-9]+", "-", f"{name}-{department}".lower()).strip("-"),
                    "name": department,
                    "study_guide": guide,
                }
                for department, guide in DEPARTMENT_GUIDES.get(name, {}).items()
            ],
        }
        for name in COLLEGES
    ],
}

"""Erbil Polytechnic University directory and its public source links."""

import re

from study_data import load_guides


PROGRAMS = "https://epu.edu.iq/en/programs"
REGISTRATION = "https://apply.epu.edu.iq/?lang=E"
ARCHIVE = "https://archive.epu.edu.iq/"
DIPLOMA = ("Technical diploma",)
BACHELOR = ("Bachelor's degree",)
BOTH = DIPLOMA + BACHELOR
STUDY_GUIDES = load_guides("epu")


def registration_page(college_number):
    return f"https://apply.epu.edu.iq/college.php?id={college_number}&lang=E"


def institution(
    slug, name, kind, location, summary, sources, programs, *,
    default_awards=(), moodle_category=None, program_resources=None, existing_department_ids=None,
):
    program_resources = program_resources or {}
    existing_department_ids = existing_department_ids or {}
    departments = []
    for program in programs:
        title, awards = (program, default_awards) if isinstance(program, str) else program
        department_slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
        department_id = existing_department_ids.get(title, f"{slug}-{department_slug}")
        departments.append({
            "id": department_id,
            "name": title,
            "study_guide": STUDY_GUIDES.get(department_id),
            "awards": awards,
            "resources": program_resources.get(title, ()),
        })

    return {
        "id": slug,
        "name": name,
        "kind": kind,
        "location": location,
        "summary": summary,
        "sources": sources,
        "departments": sorted(departments, key=lambda department: department["name"]),
        "moodle_url": (
            f"https://moodle.epu.edu.iq/course/index.php?categoryid={moodle_category}"
            if moodle_category else "https://moodle.epu.edu.iq/course/index.php"
        ),
    }


epu = {
    "id": "erbil-polytechnic-university",
    "name": "Erbil Polytechnic University",
    "short_name": "EPU",
    "location": "Erbil, Kurdistan Region, Iraq",
    "summary": (
        "A public technical university with campuses in Erbil, Shaqlawa, Soran, Koya, "
        "Khabat, Choman, and Mergasor. Its undergraduate programs cover engineering, "
        "computing, health, business, and applied technology."
    ),
    "admission_year": "2026–2027",
    "official_url": "https://epu.edu.iq/en",
    "history_url": ARCHIVE + "history-of-epu/",
    "programs_url": PROGRAMS,
    "registration_url": REGISTRATION,
    "admissions_url": "https://admissions.epu.edu.iq/",
    "moodle_url": "https://moodle.epu.edu.iq/course/index.php",
    "curriculum_url": "https://bologna.epu.edu.iq/",
    "colleges": [
        institution(
            "erbil-technical-engineering-college", "Erbil Technical Engineering College",
            "College", "Erbil",
            "Engineering programs in infrastructure, energy, landscape design, and building services.",
            (("EPU undergraduate programs", PROGRAMS),
             ("Engineering college profile", ARCHIVE + "erbil-technical-engineering-college/")),
            (
                ("Civil Engineering", BACHELOR),
                "Building Services Engineering",
                ("Highway and Bridge Engineering", BACHELOR),
                "Landscape Architecture Engineering",
                ("Mechanical and Energy Engineering", BACHELOR),
            ),
            moodle_category=2,
        ),
        institution(
            "erbil-technical-health-medical-college", "Erbil Technical Health and Medical College",
            "College", "Erbil",
            "Allied health programs in rehabilitation, diagnostics, and dental technology.",
            (("EPU undergraduate programs", PROGRAMS),
             ("Health and medical college profile", ARCHIVE + "erbil-technical-health-and-medical-college/")),
            (
                "Dental Technology",
                ("Medical Laboratory Technology", BACHELOR),
                ("Medical Radiology Technology", BACHELOR),
                ("Physiotherapy", BACHELOR),
                ("Prosthetics and Orthotics", BACHELOR),
            ),
            moodle_category=4,
            program_resources={
                "Medical Laboratory Technology": (("Department profile and curriculum", ARCHIVE +
                    "erbil-technical-health-and-medical-college/medical-laboratory-technology/"),),
                "Medical Radiology Technology": (("Department profile and curriculum", ARCHIVE +
                    "medical-imaging-technology-department-2/"),),
                "Physiotherapy": (("Department profile and curriculum", ARCHIVE +
                    "erbil-technical-health-college/physiotherapy-department/"),),
            },
        ),
        institution(
            "erbil-technical-administrative-college", "Erbil Technical Administrative College",
            "College", "Erbil",
            "Undergraduate study in business, accounting, media, marketing, and translation.",
            (("College registration and programs", registration_page(3)),),
            (
                "Accounting Techniques",
                "Business Management Techniques",
                "Language Translation Techniques",
                "Marketing and International Languages",
                "Media Techniques",
            ),
            default_awards=BACHELOR,
        ),
        institution(
            "erbil-technology-college", "Erbil Technology College", "College", "Erbil",
            "Applied technology programs in construction, surveying, energy, automation, and automotive engineering.",
            (("College registration and programs", "https://apply.epu.edu.iq/college.php?id=4"),
             ("EPU undergraduate programs", PROGRAMS)),
            (
                ("Automotive Technology Engineering", BOTH),
                ("Construction and Materials Technology Engineering", BOTH),
                ("Industrial Automation Technology Engineering", BOTH),
                ("Oil and Gas Technology", DIPLOMA),
                ("Renewable Energy Technology", DIPLOMA),
                ("Road Construction", DIPLOMA),
                ("Surveying", DIPLOMA),
            ),
            moodle_category=5,
            program_resources={
                "Automotive Technology Engineering": (("Department profile and curriculum", ARCHIVE +
                    "erbil-technology-college/automotive-technology-department/"),),
                "Construction and Materials Technology Engineering": (("Department profile and curriculum", ARCHIVE +
                    "erbil-technology-college/construction-and-materials-technology-department/"),),
                "Industrial Automation Technology Engineering": (("Department profile and curriculum", ARCHIVE +
                    "erbil-technology-college/automation-industrial-technology-department/"),),
                "Road Construction": (("Department profile and curriculum", ARCHIVE +
                    "erbil-technology-college/road-construction-department/"),),
                "Surveying": (("Department profile and curriculum", ARCHIVE +
                    "erbil-technology-college/survey-department/"),),
            },
        ),
        institution(
            "shaqlawa-technical-college", "Shaqlawa Technical College", "College", "Shaqlawa",
            "Technical programs spanning health, agriculture, construction, computing, and administration.",
            (("College registration and programs", registration_page(9)),
             ("EPU undergraduate programs", PROGRAMS)),
            (
                "Architectural Techniques",
                "Building and Construction",
                ("Business Administration", BOTH),
                "Food Quality Control",
                "Information Technology",
                "Management Information Systems",
                ("Medical Laboratory Technology", BOTH),
                "Nursing",
                "Protocol and Diplomatic Practice",
                "Tourism Foundation Administration",
                ("Veterinary Technology", BOTH),
            ),
            default_awards=DIPLOMA, moodle_category=10,
        ),
        institution(
            "technical-college-computer-informatics-engineering",
            "Technical College of Computer and Informatics Engineering", "College", "Erbil",
            "Computing and engineering programs in information systems, AI and robotics, and communications technology.",
            (("EPU undergraduate programs", PROGRAMS),),
            (
                ("Information Systems Engineering", BACHELOR),
                "Artificial Intelligence and Robotics Engineering",
                "Information and Communication Technology Engineering",
            ),
            moodle_category=1007,
            existing_department_ids={
                "Information Systems Engineering": "information-systems-engineering",
                "Artificial Intelligence and Robotics Engineering": "artificial-intelligence-robotics-engineering",
                "Information and Communication Technology Engineering": "information-communication-technology-engineering",
            },
            program_resources={
                "Information Systems Engineering": (("Department profile", ARCHIVE +
                    "information-systems-engineering-department/"),),
                "Artificial Intelligence and Robotics Engineering": (
                    ("Advanced Mathematics syllabus",
                     "https://academicstaff.epu.edu.iq/directory/talhat.hassan/teaching/4731_teaching_1_20250614100943975739.pdf"),
                    ("Electronic Circuits syllabus",
                     "https://academicstaff.epu.edu.iq/directory/salar.ahmed/teaching/4353_teaching_1_20250601074329908259.pdf"),
                ),
                "Information and Communication Technology Engineering": (("Archived department profile", ARCHIVE +
                    "erbil-technology-college/information-and-communication-technology/"),),
            },
        ),
        institution(
            # The site originally published the Soran page at this address.
            "soran-technical-institute", "Soran Technical College", "College", "Soran",
            "Technical studies in healthcare, information technology, business, and communication.",
            (("EPU undergraduate programs", PROGRAMS),
             ("Soran college profile", ARCHIVE + "soran-technical-college/")),
            (
                "Accounting",
                "Business Administration",
                "Information Technology",
                "Media and Marketing",
                ("Medical Laboratory Technology", DIPLOMA),
                "Midwifery",
                ("Nursing", DIPLOMA),
                "Radiology",
            ),
            moodle_category=9,
            program_resources={
                "Medical Laboratory Technology": (("Department profile and curriculum", ARCHIVE +
                    "soran-technical-college/medical-laboratory-dept/"),),
                "Nursing": (("Department profile", ARCHIVE + "soran-technical-college/nursing-dept/"),),
            },
        ),
        institution(
            "erbil-technical-medical-institute", "Erbil Technical Medical Institute",
            "Institute", "Erbil",
            "Technical training for clinical support, diagnostic, and patient care roles.",
            (("Medical institute and department profiles", ARCHIVE + "erbil-technical-medical-institute/"),),
            (
                "Anesthesia",
                "Dental Assisting",
                "Medical Laboratory Technology",
                "Midwifery",
                "Nursing",
                "Optometry",
                "Pharmacy",
                "Radiology",
            ),
            default_awards=DIPLOMA, moodle_category=7,
            program_resources={
                title: (("Department profile", ARCHIVE + "erbil-technical-medical-institute/" + path),)
                for title, path in (
                    ("Anesthesia", "anesthesia-department/"),
                    ("Dental Assisting", "dentistry-department/"),
                    ("Medical Laboratory Technology", "medical-laboratory-technology-department/"),
                    ("Midwifery", "midwifery-department/"),
                    ("Nursing", "nurse-department/"),
                    ("Optometry", "opteomtry-department/"),
                    ("Pharmacy", "pharmacy-department/"),
                    ("Radiology", "http-erbil-technical-medical-institute/"),
                )
            },
        ),
        institution(
            "koya-technical-institute", "Koya Technical Institute", "Institute", "Koya and Taq Taq",
            "Diploma programs in health, computing, administration, and petroleum technology. EPU lists several programs at its Taq Taq location.",
            (("Institute registration and programs", registration_page(7)),
             ("Koya institute and department profiles", ARCHIVE + "koya-technical-institute/")),
            (
                "Business Administration",
                "Business Administration (Taq Taq)",
                "Community Health",
                "Information Technology",
                "Legal Administration",
                "Medical Laboratory Technology",
                "Medical Laboratory Technology (Taq Taq)",
                "Midwifery",
                "Nursing",
                "Nursing (Taq Taq)",
                "Petrochemical Technology",
                "Petroleum Technology (Production and Refining)",
                "Tourism Foundation Administration",
            ),
            default_awards=DIPLOMA, moodle_category=8,
        ),
        institution(
            "khabat-technical-institute", "Khabat Technical Institute", "Institute", "Khabat",
            "Diploma programs in community health, hydroponics, computing, and administration.",
            (("Institute registration and programs", registration_page(10)),
             ("Khabat institute and department profiles", ARCHIVE + "khabat-technical-institute/")),
            (
                "Commercial Foundations Administration",
                "Community Health",
                "Food Security and Public Health",
                "Hydroponics",
                "Information Technology",
                "Legal Administration",
            ),
            default_awards=DIPLOMA,
        ),
        institution(
            "choman-technical-institute", "Choman Technical Institute", "Institute", "Choman (Delza)",
            "Diploma-level technical study in administration, computing, and architectural techniques.",
            (("Choman institute and department profiles", ARCHIVE + "choman-technical-institute/"),
             ("Technical Architecture on EPU Academic Staff",
              "https://academicstaff.epu.edu.iq/public/faculty/mohammed.alee")),
            (
                "Business Administration",
                "Financial Administration",
                "Information Technology",
                "Technical Architecture",
            ),
            default_awards=DIPLOMA,
        ),
        institution(
            "mergasor-technical-institute", "Mergasor Technical Institute", "Institute", "Mergasor",
            "Diploma-level technical study with programs in nursing, administration, translation, and medicinal plants.",
            (("Mergasor institute and department profiles", ARCHIVE + "mergasor-technical-institute/"),
             ("Institute registration and programs", "https://apply.epu.edu.iq/college.php?id=12")),
            (
                "Business Administration",
                "Medicinal Plants",
                "Nursing",
                "Translation Techniques (English)",
            ),
            default_awards=DIPLOMA,
        ),
        institution(
            "erbil-technical-administrative-institute", "Erbil Technical Administrative Institute",
            "Institute", "Erbil",
            "Diploma programs in public and business administration, media, tourism, and information services.",
            (("Institute registration and programs", registration_page(5)),
             ("Administrative institute profile", "https://etai.epu.edu.iq/")),
            (
                "Accounting",
                "Business Administration",
                "Human Resource Management",
                "Information Techniques and Electronic Library",
                "Legal Administration",
                "Management Information Systems",
                "Marketing Management",
                "Media Techniques",
                "Quality Assurance and Insurance",
                "Tourism Foundation Administration",
                "Tour Guide Management",
                "Translation Techniques",
            ),
            default_awards=DIPLOMA, moodle_category=6,
        ),
    ],
}

from functools import lru_cache
from pathlib import Path
import re
from typing import Dict, Iterable, List

import pandas as pd

from backend.api.utils.career_role_normalizer import normalize_career
from backend.rules.role_skills import technical_skill_options


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATASETS_DIR = PROJECT_ROOT / "data" / "datasets"

CAREER_TRACKS = [
    "Software Development",
    "Artificial Intelligence",
    "Data Science",
    "Cybersecurity",
    "Networks",
    "Cloud Computing",
    "UI/UX Design",
    "Information Systems",
    "Database Administration",
    "Game Development",
]

PREFERRED_JOB_ROLES_BY_CAREER_PATH = {
    "Software Development": ["Frontend Developer", "Backend Developer", "Full Stack Developer", "Mobile App Developer", "Desktop Application Developer", "Software Tester / QA"],
    "Artificial Intelligence": ["AI Engineer", "Machine Learning Engineer", "Deep Learning Engineer", "Computer Vision Engineer", "NLP Engineer", "AI Research Assistant"],
    "Data Science": ["Data Analyst", "Data Scientist", "Business Intelligence Analyst", "Data Engineer", "Machine Learning Analyst"],
    "Cybersecurity": ["Cybersecurity Analyst", "SOC Analyst", "Penetration Tester", "Security Engineer", "Digital Forensics Analyst"],
    "Networks": ["Network Engineer", "Network Administrator", "Network Security Engineer", "Cloud Network Engineer", "Technical Support Network Specialist"],
    "Cloud Computing": ["Cloud Engineer", "DevOps Engineer", "Cloud Solutions Architect Assistant", "Cloud Security Engineer", "Site Reliability Engineer Assistant"],
    "UI/UX Design": ["UI Designer", "UX Designer", "Product Designer", "UX Researcher", "Frontend UI Developer"],
    "Information Systems": ["Business Analyst", "Systems Analyst", "ERP Specialist", "IT Project Coordinator", "IT Consultant Assistant"],
    "Database Administration": ["Database Administrator", "SQL Developer", "Data Warehouse Developer", "Database Security Assistant", "Database Performance Analyst"],
    "Game Development": ["Unity Game Developer", "Unreal Engine Developer", "Gameplay Programmer", "Game Designer", "Game Tester / QA"],
}

PREFERRED_JOB_ROLES = [role for roles in PREFERRED_JOB_ROLES_BY_CAREER_PATH.values() for role in roles]

SOFT_SKILLS = [
    "Adaptability",
    "Analytical Thinking",
    "Communication",
    "Critical Thinking",
    "Leadership",
    "Presentation",
    "Problem Solving",
    "Project Management",
    "Teamwork",
    "Time Management",
]

LANGUAGES = [
    "Arabic",
    "Chinese",
    "English",
    "French",
    "German",
    "Italian",
    "Japanese",
    "Portuguese",
    "Spanish",
    "Turkish",
]

INDUSTRIES = [
    "AI Products",
    "Cloud Services",
    "Cybersecurity",
    "E-commerce",
    "Education",
    "Enterprise Software",
    "FinTech",
    "Gaming",
    "Government Tech",
    "HealthTech",
    "Logistics",
    "Media Tech",
    "Telecom",
]

HOBBIES = [
    "Blogging",
    "Chess",
    "Coding",
    "Competitive Programming",
    "Design",
    "Gaming",
    "Open Source",
    "Photography",
    "Reading",
    "Robotics",
    "Sports",
    "Teaching",
    "Volunteering",
    "Writing",
]

PROJECT_TYPES = [
    "AI / ML Model",
    "Automation Script",
    "Cloud Deployment",
    "Cybersecurity Lab",
    "Data Analysis Dashboard",
    "Database System",
    "E-commerce Platform",
    "Graduation Project",
    "Mobile Application",
    "Networking Simulation",
    "Portfolio Website",
    "Recommendation System",
    "Web Application",
]

INTERNSHIP_ROLES = [
    "Backend Intern",
    "Cloud / DevOps Intern",
    "Cybersecurity Intern",
    "Data Analyst Intern",
    "Frontend Intern",
    "IT Support Intern",
    "Machine Learning Intern",
    "Network Engineering Intern",
    "QA Intern",
    "Software Development Intern",
    "UI/UX Intern",
]

VOLUNTEER_ACTIVITIES = [
    "ACM / ICPC Team",
    "Community Teaching",
    "Google Developer Student Club",
    "IEEE Student Branch",
    "Open Source Contributor",
    "Peer Mentor",
    "Tech Event Organizer",
    "Workshop Speaker",
]

CHALLENGES = [
    "Choosing a career path",
    "English communication",
    "Finding internships",
    "Interview preparation",
    "Lack of projects",
    "Low confidence",
    "Time management",
    "Weak fundamentals",
]

ENJOY_TASKS = [
    "Analyzing business requirements",
    "Analyzing datasets",
    "Building APIs",
    "Building dashboards",
    "Building mobile apps",
    "Building web interfaces",
    "Configuring cloud infrastructure",
    "Configuring networks",
    "Debugging code",
    "Designing databases",
    "Designing user interfaces",
    "Documenting technical work",
    "Improving system performance",
    "Managing deployments",
    "Planning product features",
    "Preparing technical presentations",
    "Protecting systems from attacks",
    "Researching AI models",
    "Solving algorithms",
    "Testing software quality",
    "Training machine learning models",
    "Writing backend code",
]

DISLIKE_TASKS = [
    "Ambiguous requirements",
    "Cold calling customers",
    "Long unstructured meetings",
    "Manual data entry",
    "Networking hardware setup",
    "On-call incident response",
    "Pure design work",
    "Pure documentation work",
    "Pure math theory",
    "Repetitive testing",
    "Sales-focused work",
    "Slow debugging sessions",
    "Working alone for long periods",
    "Working with legacy code",
    "Writing long reports",
]

GOAL_6_MONTHS_BY_CAREER_PATH = {
    "Software Development": ["Build strong programming fundamentals", "Complete 2 software development projects", "Create a GitHub portfolio", "Improve problem-solving skills", "Prepare for a software development internship"],
    "Artificial Intelligence": ["Learn Python for AI", "Understand AI and machine learning fundamentals", "Build one beginner AI project", "Practice working with datasets", "Prepare for an AI-related internship"],
    "Data Science": ["Learn Excel, SQL, and Python basics", "Practice data cleaning and visualization", "Build dashboard or analysis projects", "Understand statistics basics", "Prepare for a data-related internship"],
    "Cybersecurity": ["Learn cybersecurity fundamentals", "Understand common threats and attacks", "Practice basic security tools", "Build legal security lab projects", "Prepare for a cybersecurity internship"],
    "Networks": ["Learn networking fundamentals", "Practice IP addressing and subnetting", "Build network simulation labs", "Understand routing and switching basics", "Prepare for a network internship"],
    "Cloud Computing": ["Learn cloud computing fundamentals", "Understand compute, storage, and networking services", "Practice simple cloud deployment", "Learn Linux, Git, and basic DevOps concepts", "Build one beginner cloud project"],
    "UI/UX Design": ["Learn UI/UX design fundamentals", "Practice wireframes and prototypes", "Learn Figma basics", "Create simple app or website designs", "Build a beginner design portfolio"],
    "Information Systems": ["Learn information systems fundamentals", "Practice requirement gathering", "Create process diagrams and documentation", "Understand business workflows", "Prepare for an IT or business analysis internship"],
    "Database Administration": ["Learn database fundamentals", "Practice SQL queries", "Understand backup, restore, and permissions", "Build database practice projects", "Prepare for a database-related internship"],
    "Game Development": ["Learn game development fundamentals", "Practice Unity or Unreal basics", "Build simple game mechanics", "Create one beginner game project", "Build a small game portfolio"],
}

GOAL_2_YEARS_BY_CAREER_PATH = {
    "Software Development": ["Become a Junior Software Developer", "Master one software development specialization", "Build production-ready applications", "Gain internship or real work experience", "Create a strong professional software portfolio"],
    "Artificial Intelligence": ["Become a Junior AI Engineer", "Build advanced AI projects", "Learn model deployment", "Work with real datasets and AI tools", "Prepare for AI research or industry work"],
    "Data Science": ["Become a Junior Data Analyst or Data Scientist", "Build a strong data portfolio", "Work with real business datasets", "Master dashboards, SQL, and analytics tools", "Gain real data project experience"],
    "Cybersecurity": ["Become a Junior Cybersecurity Specialist", "Work with real security tools", "Improve incident response skills", "Prepare for security certifications", "Build a professional cybersecurity portfolio"],
    "Networks": ["Become a Junior Network Engineer", "Manage and troubleshoot real networks", "Improve network security knowledge", "Prepare for networking certifications", "Work with enterprise network tools"],
    "Cloud Computing": ["Become a Junior Cloud or DevOps Engineer", "Deploy and manage cloud applications", "Build CI/CD and automation skills", "Prepare for cloud certifications", "Work with real cloud infrastructure"],
    "UI/UX Design": ["Become a Junior UI/UX Designer", "Build complete UX case studies", "Master design systems basics", "Work on real product design projects", "Create a professional design portfolio"],
    "Information Systems": ["Become a Junior Systems or Business Analyst", "Work on real information system projects", "Improve documentation and analysis skills", "Support business and technical teams", "Prepare for IT management or consulting roles"],
    "Database Administration": ["Become a Junior Database Specialist", "Manage and optimize databases", "Improve database security knowledge", "Work with reporting and data warehouse systems", "Prepare for database certifications"],
    "Game Development": ["Become a Junior Game Developer or Game Tester", "Build complete 2D or 3D games", "Improve gameplay programming or design skills", "Publish small game projects", "Work on real game development projects"],
}

GOAL_6_MONTHS = [goal for goals in GOAL_6_MONTHS_BY_CAREER_PATH.values() for goal in goals]
GOAL_2_YEARS = [goal for goals in GOAL_2_YEARS_BY_CAREER_PATH.values() for goal in goals]

WHY_THIS_CAREER = [
    "It matches my strongest technical skills",
    "It matches my university track",
    "It offers strong job opportunities in Egypt",
    "It supports remote or hybrid work",
    "It fits my interest in AI and automation",
    "It fits my interest in building software products",
    "It fits my interest in data and decision making",
    "It fits my interest in networks and infrastructure",
    "It fits my interest in security and protection",
]

EGYPT_LOCATIONS = [
    "Cairo",
    "Giza",
    "Alexandria",
    "Mansoura",
    "Tanta",
    "Zagazig",
    "Ismailia",
    "Port Said",
    "Suez",
    "Asyut",
    "No Preference",
]


def _read_csv(filename: str, columns: List[str] | None = None) -> pd.DataFrame:
    path = DATASETS_DIR / filename
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path, usecols=columns)
    except Exception:
        return pd.DataFrame()


def _split_values(values: Iterable[str]) -> List[str]:
    out = []
    for value in values:
        if pd.isna(value):
            continue
        for part in re.split(r"[,;|]+", str(value)):
            text = re.sub(r"\s+", " ", part).strip()
            if text:
                out.append(text.title() if text.isupper() else text)
    return out


def _unique(values: Iterable[str], limit: int | None = None) -> List[str]:
    seen = set()
    out = []
    ignored = {"nan", "none", "not specified", "n/a", "na", "-", "israel", "il"}
    for value in values:
        text = re.sub(r"\s+", " ", str(value)).strip()
        if not text:
            continue
        key = text.casefold()
        if key in ignored or key in seen:
            continue
        seen.add(key)
        out.append(text)
        if limit and len(out) >= limit:
            break
    return out


def _sorted(values: Iterable[str]) -> List[str]:
    return sorted(_unique(values), key=str.casefold)


def _clean_course_title(value: str) -> str:
    text = re.sub(r"\s+", " ", str(value)).strip()
    text = re.sub(r"\s+-\s+Cohort\s+\d+\s*\(Part\s+\d+\)\s*$", "", text, flags=re.I)
    text = re.sub(r"\s+-\s+Cohort\s+\d+\s*$", "", text, flags=re.I)
    text = re.sub(r"\s+\(Part\s+\d+\)\s*$", "", text, flags=re.I)
    return text.strip()


def _normalize_track_label(value: str) -> str:
    text = re.sub(r"\s+", " ", str(value)).strip()
    if not text:
        return ""
    return normalize_career(text)


@lru_cache(maxsize=1)
def get_input_options() -> Dict[str, List[str]]:
    courses = _read_csv(
        "digital_twin_courses_1500_cleaned.csv",
        ["CourseTitle", "SkillsGained", "CourseProvider", "Track"],
    )
    jobs = _read_csv(
        "egypt_jobs_full_1500_cleaned.csv",
        ["job_title", "company", "location", "required_skills", "preferred_certificates"],
    )

    course_titles = _sorted(_clean_course_title(title) for title in courses.get("CourseTitle", []))[:250]
    course_providers = _sorted(courses.get("CourseProvider", []))[:40]
    job_roles = list(PREFERRED_JOB_ROLES)
    companies = _sorted(jobs.get("company", []))[:120]
    locations = list(EGYPT_LOCATIONS)
    certifications = _sorted(
        _split_values(jobs.get("preferred_certificates", []))
        + [
            title
            for title in course_titles
            if any(token in title.casefold() for token in ["aws academy", "aws certified", "hcia", "hcip"])
        ]
    )[:120]
    technical_skills = technical_skill_options()

    tracks = list(CAREER_TRACKS)

    return {
        "academic_levels": ["Year 1", "Year 2", "Year 3", "Year 4"],
        "academic_years": ["Year 1", "Year 2", "Year 3", "Year 4"],
        "graduation_years": [str(year) for year in range(2026, 2041)],
        "departments": ["Computer Science", "Artificial Intelligence", "Network", "Information System"],
        "career_paths": tracks,
        "career_tracks": tracks,
        "preferred_tracks": tracks,
        "preferred_job_roles_by_career_path": PREFERRED_JOB_ROLES_BY_CAREER_PATH,
        "goal_6_months_by_career_path": GOAL_6_MONTHS_BY_CAREER_PATH,
        "goal_2_years_by_career_path": GOAL_2_YEARS_BY_CAREER_PATH,
        "technical_skills": technical_skills,
        "soft_skills": _sorted(SOFT_SKILLS),
        "languages": _sorted(LANGUAGES),
        "certifications": certifications,
        "course_titles": course_titles,
        "course_providers": course_providers,
        "job_roles": job_roles,
        "companies": companies,
        "countries": ["Egypt"],
        "locations": locations,
        "work_types": ["Remote", "On-site", "Hybrid", "No Preference"],
        "company_types": ["Startup", "Corporate", "Government", "Freelance", "No Preference"],
        "industries": _sorted(INDUSTRIES),
        "hobbies": _sorted(HOBBIES),
        "enjoy_tasks": _sorted(ENJOY_TASKS),
        "dislike_tasks": _sorted(DISLIKE_TASKS),
        "project_types": _sorted(PROJECT_TYPES),
        "internship_roles": _sorted(INTERNSHIP_ROLES),
        "volunteer_activities": _sorted(VOLUNTEER_ACTIVITIES),
        "learning_platforms": ["Coursera", "Udemy", "edX", "MIT OpenCourseWare", "Kaggle", "YouTube", "None"],
        "learning_styles": ["Visual", "Reading", "Practice-based", "Video-based", "Project-based"],
        "learning_speeds": ["Slow", "Normal", "Fast"],
        "daily_hours": ["1", "2", "3", "4", "5", "6"],
        "weekly_days": ["2", "3", "4", "5", "6", "7"],
        "goal_6_months": _sorted(GOAL_6_MONTHS),
        "goal_2_years": _sorted(GOAL_2_YEARS),
        "why_this_career": _sorted(WHY_THIS_CAREER),
        "challenges": _sorted(CHALLENGES),
    }

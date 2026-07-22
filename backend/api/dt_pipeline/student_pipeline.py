"""
Student Digital Twin Pipeline

The pipeline keeps the user's selected career goal as the target path, then
uses the local course and Egypt jobs datasets to build recommendations and a
structured roadmap that the UI can render as the final student plan.
"""

from __future__ import annotations

import csv
import os
import re
from urllib.error import HTTPError, URLError
from urllib.parse import quote_plus, unquote_plus, urlparse
from urllib.request import Request, urlopen
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence

from backend.api.utils.career_role_normalizer import DEFAULT_CAREER, normalize_career, normalize_role
from backend.services.roadmap_generator import generate_rule_based_roadmap
from backend.rules.role_skills import CAREER_CATEGORY_SKILLS, ROLE_SKILLS, missing_skills_for_path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
COURSE_DATASET = "digital_twin_courses_1500_cleaned.csv"
JOBS_DATASET = "egypt_jobs_full_1500_cleaned.csv"


def _ordered_unique_values(values: Iterable[str]) -> List[str]:
    output: List[str] = []
    seen = set()
    for value in values:
        text = str(value or "").strip()
        key = re.sub(r"[^a-z0-9#]+", "", text.casefold())
        if text and key not in seen:
            output.append(text)
            seen.add(key)
    return output


SKILL_DATABASE: Dict[str, List[str]] = {
    career_path: _ordered_unique_values(
        [
            *CAREER_CATEGORY_SKILLS.get(career_path, []),
            *[
                skill
                for role_skills in roles.values()
                for skill in role_skills
            ],
        ]
    )
    for career_path, roles in ROLE_SKILLS.items()
}


COURSE_TRACKS_BY_CAREER = {
    "Software Development": {"Software", "DevOps", "Cloud"},
    "Artificial Intelligence": {"ML", "Data"},
    "Data Science": {"Data", "ML"},
    "Cybersecurity": {"Security", "Networking", "Cloud"},
    "Networks": {"Networking", "Security"},
    "Cloud Computing": {"Cloud", "DevOps", "Networking"},
    "UI/UX Design": {"Software", "Design"},
    "Information Systems": {"Software", "Data"},
    "Database Administration": {"Data", "Software"},
    "Game Development": {"Software"},
}


JOB_DEPARTMENTS_BY_CAREER = {
    "Software Development": {"Software"},
    "Artificial Intelligence": {"AI", "Data"},
    "Data Science": {"Data", "AI"},
    "Cybersecurity": {"Other", "Network", "Cloud/DevOps"},
    "Networks": {"Network"},
    "Cloud Computing": {"Cloud/DevOps", "Network"},
    "UI/UX Design": {"Software", "Other"},
    "Information Systems": {"Software", "Data", "Other"},
    "Database Administration": {"Data", "Software"},
    "Game Development": {"Software", "Other"},
}


ROLE_TERMS_BY_CAREER = {
    "Software Development": ["software", "frontend", "backend", "full stack", "developer", "mobile", "qa"],
    "Artificial Intelligence": ["ai", "machine learning", "deep learning", "computer vision", "nlp"],
    "Data Science": ["data", "analyst", "scientist", "bi", "warehouse"],
    "Cybersecurity": ["security", "cyber", "soc", "penetration", "forensics"],
    "Networks": ["network", "systems administrator", "it support", "routing", "switching"],
    "Cloud Computing": ["cloud", "devops", "site reliability", "sre"],
    "UI/UX Design": ["ui", "ux", "product designer", "figma", "user research"],
    "Information Systems": ["business analyst", "systems analyst", "erp", "consultant", "project coordinator"],
    "Database Administration": ["database", "sql", "warehouse", "dba"],
    "Game Development": ["game", "unity", "unreal", "gameplay"],
}


COURSE_TERMS_BY_CAREER = {
    "Software Development": ["software", "developer path", "full-stack", "microservices", "spring", "javascript", "react", "rest api"],
    "Artificial Intelligence": ["ai", "machine learning", "ml", "tensorflow", "pytorch", "neural"],
    "Data Science": ["data", "analytics", "bi", "big data", "warehouse", "dashboard"],
    "Cybersecurity": ["security", "cyber", "iam", "compliance", "forensics"],
    "Networks": ["datacom", "network", "routing", "switching", "packet"],
    "Cloud Computing": ["cloud", "devops", "aws", "azure", "serverless", "docker"],
    "UI/UX Design": ["ui", "ux", "figma", "wireframe", "prototype", "design"],
    "Information Systems": ["business", "systems", "requirements", "erp", "process"],
    "Database Administration": ["database", "sql", "warehouse", "query", "backup"],
    "Game Development": ["game", "unity", "unreal", "c#", "gameplay"],
}


PROJECTS_BY_CAREER = {
    "Software Development": [
        "Build a REST API with validation and tests",
        "Create a database-backed CRUD app",
        "Publish a full-stack project with authentication and documentation",
    ],
    "Artificial Intelligence": [
        "Train and evaluate a small ML model with a clean notebook",
        "Build an NLP classifier or chatbot using a documented dataset",
        "Deploy a model inference API and show monitoring metrics",
    ],
    "Data Science": [
        "Create an EDA report with clear visualizations",
        "Build a predictive model and explain evaluation metrics",
        "Publish a dashboard that answers a real business question",
    ],
    "Cybersecurity": [
        "Complete a legal CTF write-up portfolio",
        "Run a secure Linux hardening checklist in a lab VM",
        "Document a network scan and risk report for a demo environment",
    ],
    "Networks": [
        "Design a Packet Tracer topology with routing notes",
        "Capture and explain traffic with Wireshark",
        "Build a small network security checklist and incident report",
    ],
    "Cloud Computing": [
        "Deploy a small web app on a cloud VM",
        "Containerize an API with Docker and basic CI/CD",
        "Create a monitored cloud architecture diagram and cost estimate",
    ],
    "UI/UX Design": [
        "Create a clickable Figma prototype for a real user flow",
        "Write a UX case study with personas, wireframes, and usability findings",
        "Build a UI portfolio piece with responsive states and accessibility notes",
    ],
    "Information Systems": [
        "Document a business workflow and translate it into requirements",
        "Create process diagrams and a simple system specification",
        "Build a mini dashboard or report for stakeholder decision making",
    ],
    "Database Administration": [
        "Design a normalized database schema with sample data",
        "Create backup, restore, indexing, and permission practice scripts",
        "Build a query optimization report from a small SQL project",
    ],
    "Game Development": [
        "Build a small 2D game loop with scoring and collision",
        "Prototype one gameplay mechanic in Unity or Unreal",
        "Publish a playable game build with testing notes",
    ],
}

ADVANCED_SKILL_FOCUS_BY_CAREER = {
    "Software Development": ["Testing", "Clean Code", "System Design", "Technical Documentation"],
    "Artificial Intelligence": ["Model Evaluation", "MLOps", "Experiment Tracking", "API Deployment"],
    "Data Science": ["Dashboard Design", "Model Evaluation", "Business Reporting", "Data Storytelling"],
    "Cybersecurity": ["Threat Reporting", "Incident Response", "Vulnerability Assessment", "Security Documentation"],
    "Networks": ["Troubleshooting", "Network Documentation", "Incident Response", "Monitoring"],
    "Cloud Computing": ["CI/CD", "Monitoring", "Infrastructure as Code", "Cloud Security"],
    "UI/UX Design": ["Design Systems", "Accessibility", "Usability Testing", "Portfolio Case Studies"],
    "Information Systems": ["Business Documentation", "Process Modeling", "Stakeholder Communication", "Solution Analysis"],
    "Database Administration": ["Performance Monitoring", "Query Optimization", "Backup Planning", "Database Security"],
    "Game Development": ["Gameplay Prototyping", "Game Testing", "Optimization", "Publishing"],
}


SKILL_SYNONYMS = {
    "agile": "Agile / Scrum",
    "agilescrum": "Agile / Scrum",
    "api": "REST APIs",
    "apis": "REST APIs",
    "artificialintelligence": "Artificial Intelligence",
    "aws": "AWS",
    "azure": "Azure",
    "bashshell": "Bash / Shell",
    "bi": "Power BI",
    "bigdata": "Big Data",
    "c": "C",
    "csharp": "C#",
    "cplusplus": "C++",
    "cicd": "CI/CD",
    "ci/cd": "CI/CD",
    "css3": "CSS",
    "datastructures": "Data Structures",
    "dbdesign": "Database Design",
    "deeplearning": "Deep Learning",
    "firewall": "Firewalls",
    "firewalls": "Firewalls",
    "gcp": "GCP",
    "generativeai": "Generative AI",
    "git": "Git / GitHub",
    "github": "Git / GitHub",
    "gitgithub": "Git / GitHub",
    "html5": "HTML",
    "javascript": "JavaScript",
    "js": "JavaScript",
    "linuxubuntucentos": "Linux",
    "machinelearning": "Machine Learning",
    "ml": "Machine Learning",
    "mlops": "MLOps",
    "networking": "Networking",
    "networksecurity": "Network Security",
    "nlp": "NLP",
    "node": "Node.js",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "nosql": "NoSQL",
    "numpy": "NumPy",
    "oop": "OOP",
    "pandas": "Pandas",
    "penetrationtesting": "Penetration Testing",
    "pentersting": "Penetration Testing",
    "pentesting": "Penetration Testing",
    "powerbi": "Power BI",
    "pytorch": "PyTorch",
    "react": "React",
    "reactjs": "React",
    "react.js": "React",
    "restapi": "REST APIs",
    "restapis": "REST APIs",
    "routingandswitching": "Routing & Switching",
    "scikitlearn": "Scikit-learn",
    "siem": "SIEM",
    "sql": "SQL",
    "tcpip": "TCP/IP",
    "tensorflow": "TensorFlow",
    "typescript": "TypeScript",
}


PROVIDER_TRUST = {
    "AWS": 10,
    "COURSERA": 9,
    "EDX": 9,
    "GOOGLE": 9,
    "HUAWEI": 10,
    "MICROSOFT": 9,
    "UDEMY": 7,
}


RESULT_SCHEMA_VERSION = "2026.05.results.v1"

REQUIRED_RESULT_INPUTS = [
    "full_name",
    "email",
    "department",
    "academic_year",
    "academic_level",
    "gpa",
    "languages",
    "desired_career_path",
    "grad_year",
]


def run_student_pipeline(student: Dict[str, Any]) -> Dict[str, Any]:
    """Generate the student's digital twin, recommendations, and roadmap."""

    student = dict(student or {})
    original_desired_career = student.get("desired_career_path")
    name = student.get("name") or student.get("full_name") or student.get("student_name")
    technical_skills = _dedupe(_canonical_skill(s) for s in _meaningful_list(student.get("technical_skills")))
    soft_skills = _meaningful_list(student.get("soft_skills"))
    entered_skills = _dedupe([*technical_skills, *soft_skills])
    desired_career_path = _normalize_track(student.get("desired_career_path"))
    preferred_track = _normalize_track(student.get("preferred_track"), fallback=desired_career_path)
    if _is_unsure_track(original_desired_career) or _is_unsure_track(preferred_track):
        target_track = _infer_target_track(student)
    else:
        target_track = desired_career_path or preferred_track or DEFAULT_CAREER
    target_track = _normalize_track(target_track)
    preferred_job_role = normalize_role(
        (_meaningful_list(student.get("preferred_job_roles")) or [student.get("desired_job_role") or student.get("dream_job") or ""])[0],
        target_track,
    )
    student["desired_career_path"] = target_track
    student["preferred_track"] = target_track
    student["preferred_job_roles"] = [preferred_job_role] if preferred_job_role else []
    student["desired_job_role"] = preferred_job_role
    student["dream_job"] = preferred_job_role

    skill_result = missing_skills_for_path(
        department=student.get("department"),
        career_path=target_track,
        preferred_job_role=preferred_job_role,
        selected_skills=technical_skills,
        soft_skills=soft_skills,
    )
    required_skills = skill_result["required_skills"] or SKILL_DATABASE.get(target_track, SKILL_DATABASE[DEFAULT_CAREER])
    selected_for_match = skill_result["selected_skills"] or entered_skills
    missing_skills = skill_result["missing_skills"] if skill_result["required_skills"] else [
        skill for skill in required_skills if _skill_key(skill) not in {_skill_key(current) for current in selected_for_match}
    ]
    learned_required_skills = skill_result["learned_skills"] or [
        skill for skill in required_skills if _skill_key(skill) in {_skill_key(current) for current in selected_for_match}
    ]
    learned_skills = _dedupe([*entered_skills, *learned_required_skills])

    career_probabilities = _calculate_career_probabilities(
        target_track=target_track,
        technical_skills=technical_skills,
        interests=_meaningful_list(student.get("interests")),
    )

    course_items = _recommend_courses(
        student=student,
        target_track=target_track,
        required_skills=required_skills,
        missing_skills=missing_skills,
        technical_skills=technical_skills,
        limit=8,
    )

    job_matches = _recommend_jobs(
        student=student,
        target_track=target_track,
        required_skills=required_skills,
        technical_skills=technical_skills,
        limit=6,
    )

    recommended_certifications = _recommended_certifications(job_matches, target_track)
    roadmap_student = dict(student)
    roadmap_student["desired_career_path"] = target_track
    roadmap_student["preferred_track"] = target_track
    roadmap_student["preferred_job_roles"] = [preferred_job_role] if preferred_job_role else []
    roadmap_student["desired_job_role"] = preferred_job_role
    roadmap_student["dream_job"] = preferred_job_role
    roadmap = generate_rule_based_roadmap(
        student=roadmap_student,
        required_skills=required_skills,
        missing_skills=missing_skills,
        selected_skills=technical_skills,
    )
    roadmap["phases"] = [
        {
            "id": "phase0",
            "phase_id": "phase0",
            "phase_name": "Profile Confirmation",
            "phase_order": 0,
            "tag": "Profile Confirmation",
            "title": "Phase 0 - Confirm Student Information",
            "subtitle": "Before roadmap starts",
            "duration": "1 review session",
            "summary": "Review the submitted profile and confirm it before starting the generated roadmap.",
            "description": (
                "This phase freezes the submitted data for the current result. "
                "Use the edit option before confirming if any personal, academic, career, skill, or photo information is incorrect."
            ),
            "purpose": "Confirm student data before starting Phase 1.",
            "total_tasks": 0,
            "completed_tasks": 0,
            "phase_progress": 0,
            "status": "not_started",
            "skills": [],
            "confirmation_items": _attach_edit_urls(
                _phase0_confirmation_items(
                    student=student,
                    target_track=target_track,
                    technical_skills=technical_skills,
                    daily_hours=roadmap["schedule"]["daily_learning_hours"],
                    weekly_days=roadmap["schedule"]["days_per_week"],
                    learning_speed=roadmap["schedule"]["learning_speed"],
                ),
                student.get("student_id"),
            ),
            "courses": [],
            "projects": [],
            "actions": [],
            "tasks": [],
            "why": "Confirming these fields locks the current profile for this result and unlocks the generated roadmap.",
            "links": [],
        },
        *roadmap["phases"],
    ]

    strengths = _derive_strengths_from_profile(student, target_track, required_skills, technical_skills, soft_skills)
    weaknesses = _derive_weaknesses_from_profile(student, target_track, missing_skills)
    progress_metrics = _build_progress_metrics(
        student=student,
        required_skills=required_skills,
        technical_skills=selected_for_match,
        missing_skills=missing_skills,
        readiness_score=0,
    )
    weekly_study_plan = _build_weekly_study_plan(student, missing_skills or required_skills, target_track)
    six_month_plan = _build_time_horizon_plan(
        student=student,
        target_track=target_track,
        focus_skills=missing_skills or required_skills,
        months=6,
    )
    two_year_plan = _build_time_horizon_plan(
        student=student,
        target_track=target_track,
        focus_skills=missing_skills or required_skills,
        months=24,
    )
    recommended_projects = _recommended_projects_for_student(student, target_track, missing_skills)
    interactive_academic_planner = _build_interactive_academic_planner(
        student=student,
        target_track=target_track,
        missing_skills=missing_skills,
        course_items=course_items,
        weekly_study_plan=weekly_study_plan,
        progress_metrics=progress_metrics,
    )

    skills_with_scores = _build_skill_scores(required_skills, selected_for_match)
    recommended_job_roles = _unique([job["job_title"] for job in job_matches])[:5]
    if not recommended_job_roles:
        recommended_job_roles = []

    recommended_companies = _unique([job["company"] for job in job_matches])[:6]
    if not recommended_companies:
        recommended_companies = []

    data_sources = {
        "courses_dataset": COURSE_DATASET,
        "jobs_dataset": JOBS_DATASET,
        "courses_loaded": len(_load_courses()),
        "jobs_loaded": len(_load_jobs()),
    }
    result_sections = _build_result_sections(
        student=student,
        target_track=target_track,
        required_skills=required_skills,
        technical_skills=selected_for_match,
        soft_skills=soft_skills,
        missing_skills=missing_skills,
        course_items=course_items,
        job_matches=job_matches,
        recommended_job_roles=recommended_job_roles,
        recommended_companies=recommended_companies,
        recommended_certifications=recommended_certifications,
        career_probabilities=career_probabilities,
        data_sources=data_sources,
        strengths=strengths,
        weaknesses=weaknesses,
        progress_metrics=progress_metrics,
        interactive_academic_planner=interactive_academic_planner,
        weekly_study_plan=weekly_study_plan,
        six_month_plan=six_month_plan,
        two_year_plan=two_year_plan,
        recommended_projects=recommended_projects,
    )
    progress_metrics = _build_progress_metrics(
        student=student,
        required_skills=required_skills,
        technical_skills=selected_for_match,
        missing_skills=missing_skills,
        readiness_score=result_sections.get("skills_readiness", {}).get("readiness_score", 0),
    )
    interactive_academic_planner["academic_readiness_score"] = progress_metrics["academic_readiness"]
    result_sections["progress_metrics"] = progress_metrics
    result_sections["interactive_academic_planner"] = interactive_academic_planner
    avatar_dashboard_data = _build_avatar_dashboard_data(
        student=student,
        progress_metrics=progress_metrics,
        strengths=strengths,
        weaknesses=weaknesses,
        roadmap=roadmap,
        interactive_academic_planner=interactive_academic_planner,
        technical_skills=selected_for_match,
        learned_skills=learned_skills,
        missing_skills=missing_skills,
    )
    result_sections["avatar_dashboard_data"] = avatar_dashboard_data

    return {
        "student_name": name,
        "desired_career_path": target_track,
        "preferred_track": target_track,
        "best_track": target_track,
        "target_track": target_track,
        "preferred_job_role": preferred_job_role,
        "desired_job_role": preferred_job_role,
        "preferred_job_roles": [preferred_job_role] if preferred_job_role else [],
        "student_profile_summary": _build_student_profile_summary(student, target_track, technical_skills),
        "best_career_recommendation": {
            "career_path": target_track,
            "reason": _career_recommendation_reason(student, target_track, technical_skills, missing_skills),
            "source": "selected_goal" if not _is_unsure_track(original_desired_career) else "inferred_from_profile",
        },
        "required_skills": required_skills,
        "current_skills": technical_skills,
        "selected_skills": technical_skills,
        "learned_skills": learned_skills,
        "soft_skills": soft_skills,
        "missing_skills": missing_skills,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "recommended_courses": [course["course_name"] for course in course_items],
        "recommended_course_items": course_items,
        "recommended_job_roles": recommended_job_roles,
        "recommended_companies": recommended_companies,
        "recommended_job_matches": job_matches,
        "recommended_certifications": recommended_certifications,
        "recommended_projects": recommended_projects,
        "roadmap": roadmap,
        "roadmap_phases": roadmap["phases"],
        "weekly_study_plan": weekly_study_plan,
        "six_month_plan": six_month_plan,
        "two_year_plan": two_year_plan,
        "interactive_academic_planner": interactive_academic_planner,
        "progress_metrics": progress_metrics,
        "avatar_dashboard_data": avatar_dashboard_data,
        "avatar_payload": student.get("avatar_payload") or student.get("avatar_data") or {},
        "input_summary": student,
        "skills": skills_with_scores,
        "career_probabilities": career_probabilities,
        "result_sections": result_sections,
        "data_sources": data_sources,
    }


def _resolve_dataset_path(filename: str) -> Path:
    env_dir = os.environ.get("DATASETS_DIR")
    candidates = []
    if env_dir:
        candidates.append(Path(env_dir) / filename)
    candidates.append(PROJECT_ROOT / "data" / "datasets" / filename)
    candidates.append(PROJECT_ROOT / filename)

    for path in candidates:
        if path.exists():
            return path
    return candidates[0]


@lru_cache(maxsize=1)
def _load_courses() -> List[Dict[str, str]]:
    return _load_csv(_resolve_dataset_path(COURSE_DATASET))


@lru_cache(maxsize=1)
def _load_jobs() -> List[Dict[str, str]]:
    return _load_csv(_resolve_dataset_path(JOBS_DATASET))


def _load_csv(path: Path) -> List[Dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def _as_list(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, list):
        raw_items = value
    elif isinstance(value, (tuple, set)):
        raw_items = list(value)
    else:
        text = str(value).replace("\u060c", ",")
        raw_items = re.split(r"[,;\n|]+", text)
    return [re.sub(r"\s+", " ", str(item)).strip() for item in raw_items if str(item).strip()]


def _is_none_option(value: Any) -> bool:
    text = re.sub(r"\s+", " ", str(value or "").casefold()).strip()
    if not text:
        return False
    return (
        "لا يوجد" in text
        or "no / none" in text
        or text in {"none", "no", "no internship yet", "no projects yet", "no completed courses", "no certifications"}
        or text.startswith("no ")
    )


def _meaningful_list(value: Any) -> List[str]:
    return [item for item in _as_list(value) if not _is_none_option(item)]


def _dedupe(items: Iterable[str]) -> List[str]:
    seen = set()
    output = []
    for item in items:
        key = str(item).casefold()
        if item and key not in seen:
            seen.add(key)
            output.append(str(item))
    return output


def _unique(items: Iterable[str]) -> List[str]:
    return _dedupe(str(item).strip() for item in items if str(item).strip())


def _skill_key(value: Any) -> str:
    return re.sub(r"[^a-z0-9#+]+", "", str(value or "").casefold())


def _canonical_skill(skill: Any) -> str:
    text = re.sub(r"\s+", " ", str(skill or "")).strip()
    if not text:
        return ""
    key = _skill_key(text)
    return SKILL_SYNONYMS.get(key, text)


def _canonical_skills(skills: Any) -> List[str]:
    return _dedupe(_canonical_skill(skill) for skill in _as_list(skills))


def _normalize_track(track: Any, fallback: str = DEFAULT_CAREER) -> str:
    return normalize_career(track, fallback=fallback)


def _is_unsure_track(track: Any) -> bool:
    text = str(track or "").casefold()
    return "not sure" in text or "still exploring" in text


def _infer_target_track(student: Dict[str, Any], fallback: str = DEFAULT_CAREER) -> str:
    """Infer a track when the student selected Not Sure Yet."""
    evidence = " ".join(
        _as_list(student.get("technical_skills"))
        + _as_list(student.get("interests"))
        + _as_list(student.get("favourite_tech"))
        + _as_list(student.get("industries_loved"))
        + _as_list(student.get("hobbies"))
        + _as_list(student.get("completed_courses"))
        + _as_list(student.get("projects"))
    ).casefold()

    scores = {}
    for track, required in SKILL_DATABASE.items():
        score = 0
        for skill in required:
            if _skill_key(skill) and _skill_key(skill) in _skill_key(evidence):
                score += 3
        for term in ROLE_TERMS_BY_CAREER.get(track, []):
            if term in evidence:
                score += 4
        if track.casefold() in str(student.get("preferred_track") or "").casefold():
            score += 6
        scores[track] = score

    best_track, best_score = max(scores.items(), key=lambda item: item[1])
    return best_track if best_score > 0 else fallback


def _department_key(department: Any) -> str:
    value = str(department or "").strip().casefold()
    if "artificial" in value or value == "ai":
        return "AI"
    if "information" in value or value == "is":
        return "IS"
    if "network" in value:
        return "Network"
    return "CS"


def _course_department_match(student_department: Any, course_department: Any) -> bool:
    return _department_key(student_department) == _department_key(course_department)


def _clean_course_title(title: Any) -> str:
    text = re.sub(r"\s+", " ", str(title or "")).strip()
    text = re.sub(r"\s*-\s*Cohort\s+\d+.*$", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s*\(Part\s+\d+\)", "", text, flags=re.IGNORECASE)
    return text.strip(" -")


def _recommend_courses(
    student: Dict[str, Any],
    target_track: str,
    required_skills: Sequence[str],
    missing_skills: Sequence[str],
    technical_skills: Sequence[str],
    limit: int,
) -> List[Dict[str, Any]]:
    courses = _load_courses()
    if not courses:
        return _fallback_course_items(target_track, missing_skills, limit)

    target_course_tracks = COURSE_TRACKS_BY_CAREER.get(target_track, {"Software"})
    missing_keys = {_skill_key(skill) for skill in missing_skills}
    required_keys = {_skill_key(skill) for skill in required_skills}
    completed_keys = {_skill_key(_clean_course_title(title)) for title in _as_list(student.get("completed_courses"))}
    completed_keys.update(_skill_key(_clean_course_title(title)) for title in _as_list(student.get("external_courses")))

    scored: List[Dict[str, Any]] = []
    seen_titles = set()

    for row in courses:
        title = _clean_course_title(row.get("CourseTitle"))
        provider = str(row.get("CourseProvider") or "Dataset").strip()
        title_key = _skill_key(f"{provider} {title}")
        if not title or title_key in seen_titles:
            continue
        seen_titles.add(title_key)

        row_track = str(row.get("Track") or "").strip()
        row_skills = _canonical_skills(row.get("SkillsGained"))
        row_skill_keys = {_skill_key(skill) for skill in row_skills}
        missing_hits = [skill for skill in missing_skills if _skill_key(skill) in row_skill_keys]
        required_hits = [skill for skill in required_skills if _skill_key(skill) in row_skill_keys]

        title_text = f"{title} {row.get('Description', '')}".casefold()
        track_match = row_track in target_course_tracks or any(
            term in title_text for term in COURSE_TERMS_BY_CAREER.get(target_track, [])
        )
        department_match = _course_department_match(student.get("department"), row.get("Department"))
        already_done = _skill_key(title) in completed_keys
        provider_score = PROVIDER_TRUST.get(provider.upper(), 7)
        level_score = _course_level_score(row.get("Level"), student.get("academic_level"))

        combined_hit_count = len({_skill_key(skill) for skill in list(missing_hits) + list(required_hits)})
        if not track_match and combined_hit_count < 2:
            continue

        score = 0.0
        score += 26 if track_match else 0
        score += 8 * len(missing_hits)
        score += 4 * len(required_hits)
        score += 8 if department_match else 0
        score += provider_score
        score += level_score
        if already_done:
            score -= 18

        scored.append(
            {
                "course_name": title,
                "provider": provider,
                "level": str(row.get("Level") or "Intermediate").strip(),
                "track": row_track or "General",
                "skills_covered": row_skills,
                "covers_missing_skills": missing_hits,
                "supports_required_skills": required_hits,
                "match_percentage": max(45, min(98, round(score))),
                "reason": _course_reason(title, target_track, missing_hits, required_hits, track_match),
                "source": COURSE_DATASET,
                "url": "",
                "_score": score,
            }
        )

    scored.sort(key=lambda item: item["_score"], reverse=True)
    selected = []
    selected_clean_names = set()
    for item in scored:
        name_key = _skill_key(item["course_name"])
        if name_key in selected_clean_names:
            continue
        selected_clean_names.add(name_key)
        item.pop("_score", None)
        selected.append(item)
        if len(selected) >= limit:
            break

    return selected or _fallback_course_items(target_track, missing_skills, limit)


def _course_level_score(level: Any, academic_level: Any) -> int:
    level_key = str(level or "").casefold()
    academic_key = str(academic_level or "").casefold()
    if "beginner" in level_key and academic_key in {"freshman", "sophomore", "beginner", "year 1", "year 2"}:
        return 10
    if "intermediate" in level_key and academic_key in {"junior", "senior", "intermediate", "year 3", "year 4"}:
        return 10
    if "advanced" in level_key and academic_key in {"senior", "advanced", "fresh graduate", "year 4"}:
        return 8
    return 5


def _course_reason(
    title: str,
    target_track: str,
    missing_hits: Sequence[str],
    required_hits: Sequence[str],
    track_match: bool,
) -> str:
    if missing_hits:
        return f"Targets missing skills for {target_track}: {', '.join(missing_hits[:3])}."
    if required_hits:
        return f"Reinforces required {target_track} skills: {', '.join(required_hits[:3])}."
    if track_match:
        return f"Dataset course aligned with the {target_track} track."
    return f"Useful support course for {target_track}."


def _recommend_jobs(
    student: Dict[str, Any],
    target_track: str,
    required_skills: Sequence[str],
    technical_skills: Sequence[str],
    limit: int,
) -> List[Dict[str, Any]]:
    jobs = _load_jobs()
    if not jobs:
        return []

    target_departments = JOB_DEPARTMENTS_BY_CAREER.get(target_track, {"Software"})
    role_terms = ROLE_TERMS_BY_CAREER.get(target_track, [])
    current_keys = {_skill_key(skill) for skill in technical_skills}
    required_keys = {_skill_key(skill) for skill in required_skills}
    preferred_location = str(student.get("preferred_location") or "").strip().casefold()
    target_company = str(student.get("target_company") or "").strip().casefold()
    preferred_roles = [role.casefold() for role in _meaningful_list(student.get("preferred_job_roles"))]

    scored: List[Dict[str, Any]] = []
    seen = set()

    for row in jobs:
        title = str(row.get("job_title") or "").strip()
        company = str(row.get("company") or "").strip()
        if not title or not company:
            continue
        duplicate_key = _skill_key(f"{title} {company} {row.get('location')}")
        if duplicate_key in seen:
            continue
        seen.add(duplicate_key)

        department = str(row.get("department") or "").strip()
        location = str(row.get("location") or "Egypt").strip()
        row_skills = _canonical_skills(row.get("required_skills"))
        row_skill_keys = {_skill_key(skill) for skill in row_skills}
        covered_skills = [skill for skill in row_skills if _skill_key(skill) in current_keys]
        required_hits = [skill for skill in row_skills if _skill_key(skill) in required_keys]
        missing_for_job = [skill for skill in row_skills if _skill_key(skill) not in current_keys][:6]

        title_l = title.casefold()
        department_match = department in target_departments
        title_match = any(term in title_l for term in role_terms)
        preferred_role_match = any(role in title_l or title_l in role for role in preferred_roles)
        location_match = preferred_location and preferred_location == location.casefold()
        company_match = target_company and target_company in company.casefold()
        level_score = _job_level_score(row.get("job_level"), student.get("academic_level"))
        seniority_penalty = _job_seniority_penalty(title, row.get("job_level"), student.get("academic_level"))
        skill_overlap = len(covered_skills) / max(len(row_skills), 1)
        target_skill_overlap = len(required_hits) / max(len(required_skills), 1)

        if not (department_match or title_match or preferred_role_match or required_hits):
            continue

        score = 0.0
        score += 25 if department_match else 0
        score += 22 if title_match else 0
        score += 10 if preferred_role_match else 0
        score += 22 * skill_overlap
        score += 16 * target_skill_overlap
        score += 8 if location_match else 0
        score += 8 if company_match else 0
        score += level_score
        score -= seniority_penalty

        scored.append(
            {
                "job_id": str(row.get("job_id") or "").strip(),
                "job_title": title,
                "company": company,
                "location": location,
                "department": department,
                "level": str(row.get("job_level") or "").strip() or "Junior",
                "required_experience_years": str(row.get("required_experience_years") or "").strip(),
                "required_skills": row_skills,
                "covered_skills": covered_skills,
                "missing_skills": missing_for_job,
                "preferred_certificates": _as_list(row.get("preferred_certificates")),
                "match_percentage": max(40, min(98, round(score))),
                "reason": _job_reason(title, target_track, covered_skills, missing_for_job),
                "url": _normalize_url(row.get("job_url")),
                "source": JOBS_DATASET,
                "_score": score,
            }
        )

    scored.sort(key=lambda item: item["_score"], reverse=True)
    selected = []
    for item in scored[:limit]:
        item.pop("_score", None)
        selected.append(_attach_verified_job_link(item))
    return selected


def _job_level_score(level: Any, academic_level: Any) -> int:
    level_key = str(level or "").casefold()
    academic_key = str(academic_level or "").casefold()
    if "intern" in level_key:
        return 10 if academic_key in {"freshman", "sophomore", "junior", "beginner", "intermediate", "year 1", "year 2", "year 3"} else 6
    if "junior" in level_key:
        return 10 if academic_key in {"junior", "senior", "intermediate", "advanced", "fresh graduate", "year 3", "year 4"} else 7
    if "mid" in level_key:
        return 7 if academic_key in {"senior", "advanced", "fresh graduate", "year 4"} else 3
    return 2


def _job_seniority_penalty(title: Any, level: Any, academic_level: Any) -> int:
    label = f"{title or ''} {level or ''}".casefold()
    academic_key = str(academic_level or "").casefold()
    if any(term in label for term in ["principal", "lead"]):
        return 34
    if "senior" in label:
        return 26
    if "mid" in label and academic_key not in {"senior", "advanced", "fresh graduate", "year 4"}:
        return 12
    return 0


def _job_reason(
    title: str,
    target_track: str,
    covered_skills: Sequence[str],
    missing_for_job: Sequence[str],
) -> str:
    if covered_skills:
        return f"{title} matches {target_track} and already uses {', '.join(covered_skills[:3])}."
    if missing_for_job:
        return f"{title} is a growth target; prepare {', '.join(missing_for_job[:3])} first."
    return f"{title} is aligned with the selected {target_track} direction."


def _normalize_url(url: Any) -> str:
    text = str(url or "").strip()
    if not text:
        return ""
    text = text.replace("https//", "https://", 1).replace("http//", "http://", 1)
    if text.startswith("www."):
        text = "https://" + text

    # Check if URL is valid (not example.com or fake)
    if text.startswith(("http://", "https://")):
        # Skip fake/example URLs
        if "example.com" in text or "fake" in text.lower():
            return ""
        return text
    return ""


def _attach_verified_job_link(job: Dict[str, Any]) -> Dict[str, Any]:
    """Expose only exact, verified job-page links that came from the jobs dataset."""
    raw_url = _normalize_url(job.get("url"))
    title = str(job.get("job_title") or "job").strip()
    company = str(job.get("company") or "company").strip()

    job["dataset_url"] = raw_url
    job["url"] = ""
    job["link_label"] = ""
    job["link_type"] = "no exact dataset job link"
    job["link_verified"] = False

    if _dataset_job_url_is_exact_match(raw_url, title) and _url_is_reachable(raw_url):
        job["url"] = raw_url
        job["link_label"] = f"Open dataset job page for {title}"
        job["link_type"] = "verified exact dataset job page"
        job["link_verified"] = True

    return job


def _dataset_job_url_is_exact_match(url: str, title: str) -> bool:
    """Reject search pages, company homepages, Wuzzuf links, and vague URLs."""
    if not url or not title:
        return False

    parsed = urlparse(url)
    host = parsed.netloc.casefold()
    if "wuzzuf.net" in host:
        return False

    searchable_url_text = unquote_plus(f"{parsed.path} {parsed.query}").casefold()
    if not searchable_url_text.strip(" /?&="):
        return False

    title_tokens = [
        token
        for token in re.findall(r"[a-z0-9]+", title.casefold())
        if token not in {"junior", "senior", "mid", "level", "lead", "principal"}
    ]
    if not title_tokens:
        return False

    matched_tokens = [token for token in title_tokens if token in searchable_url_text]
    return len(matched_tokens) >= min(2, len(title_tokens))


@lru_cache(maxsize=512)
def _url_is_reachable(url: str) -> bool:
    if not url:
        return False

    for method in ("HEAD", "GET"):
        try:
            request = Request(url, method=method, headers={"User-Agent": "Mozilla/5.0"})
            with urlopen(request, timeout=4) as response:
                return 200 <= getattr(response, "status", 0) < 400
        except HTTPError as exc:
            if method == "HEAD" and exc.code in {403, 405, 429}:
                continue
            return 200 <= exc.code < 400
        except (URLError, TimeoutError, ValueError):
            if method == "HEAD":
                continue
            return False
        except Exception:
            if method == "HEAD":
                continue
            return False

    return False


def _recommended_certifications(job_matches: Sequence[Dict[str, Any]], target_track: str) -> List[str]:
    certs: List[str] = []
    for job in job_matches:
        certs.extend(job.get("preferred_certificates") or [])

    if not certs:
        fallback = {
            "Software Development": ["Huawei Full-Stack Developer", "AWS Developer Path"],
            "Artificial Intelligence": ["AWS Machine Learning Specialty", "TensorFlow Developer Certificate"],
            "Cloud Computing": ["AWS Cloud Practitioner", "Huawei HCIA-Cloud Computing"],
            "Cybersecurity": ["CompTIA Security+", "AWS Academy Cloud Security"],
            "Data Science": ["Google Data Analytics", "AWS Data Analytics"],
            "Networks": ["Huawei HCIP-Datacom", "Cisco CCNA"],
            "UI/UX Design": ["Google UX Design", "Meta Front-End Developer"],
            "Information Systems": ["Google Project Management", "Microsoft Power BI Data Analyst"],
            "Database Administration": ["Oracle Database Foundations", "Microsoft Azure Data Fundamentals"],
            "Game Development": ["Unity Certified User", "Unreal Engine Authorized Training"],
        }
        certs = fallback.get(target_track, ["Industry Certification"])

    return _unique(certs)[:4]


def _build_result_sections(
    student: Dict[str, Any],
    target_track: str,
    required_skills: Sequence[str],
    technical_skills: Sequence[str],
    soft_skills: Sequence[str],
    missing_skills: Sequence[str],
    course_items: Sequence[Dict[str, Any]],
    job_matches: Sequence[Dict[str, Any]],
    recommended_job_roles: Sequence[str],
    recommended_companies: Sequence[str],
    recommended_certifications: Sequence[str],
    career_probabilities: Dict[str, float],
    data_sources: Dict[str, Any],
    strengths: Sequence[Dict[str, str]] | None = None,
    weaknesses: Sequence[Dict[str, str]] | None = None,
    progress_metrics: Dict[str, int] | None = None,
    interactive_academic_planner: Dict[str, Any] | None = None,
    weekly_study_plan: Sequence[Dict[str, Any]] | None = None,
    six_month_plan: Dict[str, Any] | None = None,
    two_year_plan: Dict[str, Any] | None = None,
    recommended_projects: Sequence[Dict[str, Any]] | None = None,
) -> Dict[str, Any]:
    current_keys = {_skill_key(skill) for skill in technical_skills}
    matching_skills = [
        skill for skill in required_skills if _skill_key(skill) in current_keys
    ]
    skill_coverage = round((len(matching_skills) / max(len(required_skills), 1)) * 100)
    readiness_score = _calculate_readiness_score(
        student=student,
        skill_coverage=skill_coverage,
    )
    ranked_tracks = [
        {"track": track, "fit_percentage": round(probability * 100)}
        for track, probability in sorted(
            career_probabilities.items(),
            key=lambda item: item[1],
            reverse=True,
        )
    ]

    return {
        "schema_version": RESULT_SCHEMA_VERSION,
        "skills_readiness": {
            "title": "Skills",
            "target_track": target_track,
            "readiness_score": readiness_score,
            "skill_coverage_percentage": skill_coverage,
            "profile_fit_percentage": round(career_probabilities.get(target_track, 0) * 100),
            "readiness_basis": (
                "Computed from submitted technical skills, target-track required skills, "
                "GPA, projects, internships, completed courses, and certifications."
            ),
            "required_skills": list(required_skills),
            "matching_skills": matching_skills,
            "missing_skills": list(missing_skills),
            "missing_skill_recommendations": _build_missing_skill_recommendations(
                target_track=target_track,
                required_skills=required_skills,
                technical_skills=technical_skills,
                missing_skills=missing_skills,
                course_items=course_items,
                job_matches=job_matches,
            ),
            "strengths": _build_strengths(
                target_track=target_track,
                required_skills=required_skills,
                technical_skills=technical_skills,
                soft_skills=soft_skills,
            ) if strengths is None else list(strengths),
            "weaknesses": list(weaknesses or []),
            "soft_skills": list(soft_skills),
            "career_probabilities": career_probabilities,
            "ranked_tracks": ranked_tracks,
            "input_quality": _build_input_quality(student),
            "student_profile_summary": _build_student_profile_summary(student, target_track, technical_skills),
        },
        "career_matches": {
            "title": "Career Data",
            "target_track": target_track,
            "recommended_roles": _build_recommended_roles(
                recommended_job_roles,
                job_matches,
            ),
            "target_companies": _build_target_companies(
                recommended_companies,
                job_matches,
            ),
            "job_matches": list(job_matches),
            "recommended_courses": list(course_items),
            "recommended_certifications": list(recommended_certifications),
            "recommended_projects": list(recommended_projects or []),
            "dataset_alignment": {
                "courses_dataset": data_sources.get("courses_dataset"),
                "jobs_dataset": data_sources.get("jobs_dataset"),
                "courses_loaded": data_sources.get("courses_loaded", 0),
                "jobs_loaded": data_sources.get("jobs_loaded", 0),
                "selected_courses": len(course_items),
                "selected_jobs": len(job_matches),
            },
        },
        "planning": {
            "weekly_study_plan": list(weekly_study_plan or []),
            "six_month_plan": six_month_plan or {},
            "two_year_plan": two_year_plan or {},
        },
        "interactive_academic_planner": interactive_academic_planner or {},
        "progress_metrics": progress_metrics or {},
    }


def _calculate_readiness_score(student: Dict[str, Any], skill_coverage: int) -> int:
    try:
        academic_signal = min(100, max(0, float(student.get("gpa") or 0) / 4 * 100))
    except (TypeError, ValueError):
        academic_signal = 0

    evidence_count = (
        len(_meaningful_list(student.get("projects")))
        + len(_meaningful_list(student.get("internships")))
        + len(_meaningful_list(student.get("certifications")))
        + len(_meaningful_list(student.get("completed_courses")))
        + len(_meaningful_list(student.get("external_courses")))
        + len(_meaningful_list(student.get("volunteer_work")))
    )
    if str(student.get("work_experience_level") or "").casefold() not in {"", "none", "no"}:
        evidence_count += 1
    evidence_signal = min(100, evidence_count * 16)
    return round((skill_coverage * 0.65) + (academic_signal * 0.20) + (evidence_signal * 0.15))


def _clamp_percent(value: Any) -> int:
    try:
        return max(0, min(100, round(float(value))))
    except (TypeError, ValueError):
        return 0


def _gpa_score(student: Dict[str, Any]) -> int:
    try:
        return _clamp_percent((float(student.get("gpa") or 0) / 4) * 100)
    except (TypeError, ValueError):
        return 0


def _grade_summary_score(value: Any) -> int:
    text = str(value or "").casefold()
    if "high" in text:
        return 86
    if "medium" in text:
        return 64
    if "low" in text:
        return 34
    if "a" in text or "excellent" in text:
        return 92
    if "b" in text or "very good" in text:
        return 78
    if "mixed" in text:
        return 58
    if "c" in text or "good" in text:
        return 55
    if "d" in text or "pass" in text:
        return 38
    if "weak" in text:
        return 28
    return 55


def _level_signal(value: Any, default: int = 60) -> int:
    text = str(value or "").casefold()
    if "high" in text:
        return 90
    if "medium" in text or "normal" in text:
        return 68
    if "low" in text or "slow" in text:
        return 38
    if "advanced" in text or "expert" in text:
        return 86
    if "beginner" in text:
        return 42
    return default


def _build_progress_metrics(
    student: Dict[str, Any],
    required_skills: Sequence[str],
    technical_skills: Sequence[str],
    missing_skills: Sequence[str],
    readiness_score: int,
) -> Dict[str, int]:
    skill_coverage = round(
        (len(required_skills) - len(missing_skills)) / max(len(required_skills), 1) * 100
    )
    project_count = len(_meaningful_list(student.get("projects")))
    internship_count = len(_meaningful_list(student.get("internships")))
    certification_count = len(_meaningful_list(student.get("certifications")))
    soft_count = len(_meaningful_list(student.get("soft_skills")))
    course_count = len(_meaningful_list(student.get("completed_courses")))
    grade_score = _grade_summary_score(student.get("major_course_grade_summary") or student.get("major_course_grades"))
    attendance_score = _level_signal(student.get("attendance_level"), default=70)

    academic = _clamp_percent(
        (_gpa_score(student) * 0.58)
        + (grade_score * 0.22)
        + (attendance_score * 0.10)
        + (min(course_count, 6) / 6 * 10)
    )
    technical = _clamp_percent(skill_coverage)
    soft = _clamp_percent(min(100, soft_count * 18))
    project = _clamp_percent(min(100, project_count * 34))
    internship = _clamp_percent(90 if internship_count >= 2 else 65 if internship_count == 1 else 20)
    certification = _clamp_percent(90 if certification_count >= 2 else 62 if certification_count == 1 else 18)
    career = _clamp_percent(readiness_score or ((technical * 0.55) + (academic * 0.25) + (project * 0.20)))
    overall = _clamp_percent(
        (
            technical
            + soft
            + career
            + project
            + internship
            + academic
            + certification
        )
        / 7
    )

    return {
        "technical_readiness": technical,
        "soft_skills_readiness": soft,
        "career_readiness": career,
        "project_readiness": project,
        "internship_readiness": internship,
        "academic_readiness": academic,
        "certification_readiness": certification,
        "overall_digital_twin_progress": overall,
    }


def _build_student_profile_summary(
    student: Dict[str, Any],
    target_track: str,
    technical_skills: Sequence[str],
) -> str:
    academic_year = student.get("academic_year") or student.get("academic_level") or "the selected academic stage"
    gpa = student.get("gpa", "N/A")
    skills_count = len(technical_skills)
    goal = student.get("goal_6_months") or "the selected short-term goal"
    challenge = student.get("biggest_challenge") or ""
    attendance = student.get("attendance_level") or "the selected attendance level"
    return (
        f"{student.get('full_name') or 'This student'} is in {academic_year} from "
        f"{student.get('department', 'the selected department')} with GPA {gpa}. "
        f"The profile currently lists {skills_count} meaningful technical skill(s), targets {target_track}, "
        f"has {attendance} attendance, "
        f"and should focus on {goal}{f' while addressing {challenge}' if challenge else ''}."
    )


def _career_recommendation_reason(
    student: Dict[str, Any],
    target_track: str,
    technical_skills: Sequence[str],
    missing_skills: Sequence[str],
) -> str:
    if _is_unsure_track(student.get("desired_career_path")):
        return (
            f"The student selected Not Sure Yet, so {target_track} was inferred from skills, interests, "
            "completed courses, favourite technologies, and project evidence."
        )
    if missing_skills:
        return (
            f"{target_track} matches the selected career goal, but the roadmap prioritizes "
            f"{', '.join(missing_skills[:4])} because these skills are not yet in the submitted profile."
        )
    return (
        f"{target_track} fits the selected career goal and the current skill profile already covers the core requirement set."
    )


def _derive_strengths_from_profile(
    student: Dict[str, Any],
    target_track: str,
    required_skills: Sequence[str],
    technical_skills: Sequence[str],
    soft_skills: Sequence[str],
) -> List[Dict[str, str]]:
    strengths = _build_strengths(target_track, required_skills, technical_skills, soft_skills)
    if _gpa_score(student) >= 82:
        strengths.append(
            {
                "name": "Strong GPA",
                "category": "Academic",
                "reason": "The submitted GPA indicates strong academic readiness.",
                "source": "student_input",
            }
        )
    if str(student.get("attendance_level") or "").casefold() == "high":
        strengths.append(
            {
                "name": "Strong attendance",
                "category": "Academic",
                "reason": "The student selected High attendance.",
                "source": "student_input",
            }
        )
    for field, label in [
        ("completed_courses", "Completed academic coursework"),
        ("projects", "Project evidence"),
        ("certifications", "Certification evidence"),
        ("internships", "Internship exposure"),
        ("volunteer_work", "Volunteering exposure"),
    ]:
        items = _meaningful_list(student.get(field))
        if items:
            strengths.append(
                {
                    "name": label,
                    "category": "Evidence",
                    "reason": f"Submitted {len(items)} item(s): {', '.join(items[:3])}.",
                    "source": "student_input",
                }
            )
    work_level = str(student.get("work_experience_level") or "").strip()
    if work_level and work_level.casefold() not in {"none", "no"}:
        strengths.append(
            {
                "name": f"{work_level} work experience",
                "category": "Experience",
                "reason": "The submitted work experience level contributes to career readiness.",
                "source": "student_input",
            }
        )
    return strengths[:12]


def _derive_weaknesses_from_profile(
    student: Dict[str, Any],
    target_track: str,
    missing_skills: Sequence[str],
) -> List[Dict[str, str]]:
    weaknesses: List[Dict[str, str]] = []

    for skill in missing_skills[:8]:
        weaknesses.append(
            {
                "name": skill,
                "category": "Missing skill",
                "reason": f"Required for {target_track} but not selected in technical skills.",
                "source": "ai_gap_analysis",
            }
        )

    challenge = student.get("biggest_challenge")
    if challenge:
        weaknesses.append(
            {
                "name": str(challenge),
                "category": "Student challenge",
                "reason": "The student selected this as the biggest current blocker.",
                "source": "student_input",
            }
        )

    if _gpa_score(student) < 65:
        weaknesses.append(
            {
                "name": "Academic improvement needed",
                "category": "Academic",
                "reason": "The GPA indicates a need for a semester recovery and study consistency plan.",
                "source": "student_input",
            }
        )

    grade_summary = student.get("major_course_grade_summary") or student.get("major_course_grades")
    if _grade_summary_score(grade_summary) < 50:
        weaknesses.append(
            {
                "name": "Weak major course grades",
                "category": "Academic",
                "reason": "The major course grade pattern points to gaps in core academic foundations.",
                "source": "student_input",
            }
        )

    if str(student.get("attendance_level") or "").casefold() == "low":
        weaknesses.append(
            {
                "name": "Low attendance",
                "category": "Academic",
                "reason": "The selected attendance level may reduce learning consistency and academic readiness.",
                "source": "student_input",
            }
        )

    if not _meaningful_list(student.get("projects")):
        weaknesses.append(
            {
                "name": "Project readiness is weak",
                "category": "Portfolio",
                "reason": "No meaningful project was selected, so beginner portfolio projects are required.",
                "source": "student_input",
            }
        )
    if not _meaningful_list(student.get("internships")):
        weaknesses.append(
            {
                "name": "Internship readiness is weak",
                "category": "Experience",
                "reason": "No internship experience was selected.",
                "source": "student_input",
            }
        )
    if not _meaningful_list(student.get("certifications")):
        weaknesses.append(
            {
                "name": "Certification readiness is weak",
                "category": "Credentials",
                "reason": "No certification was selected, so beginner-friendly credentials should be added.",
                "source": "student_input",
            }
        )
    if _is_unsure_track(student.get("desired_career_path")):
        weaknesses.append(
            {
                "name": "Career direction is unclear",
                "category": "Career",
                "reason": "The selected career path is Not Sure Yet, so the roadmap starts with direction validation.",
                "source": "student_input",
            }
        )
    return weaknesses[:14]


def _study_capacity(student: Dict[str, Any]) -> tuple[int, int, int, str]:
    daily_hours = _positive_int(student.get("daily_learning_hours") or student.get("daily_hours"), default=2)
    weekly_days_value = student.get("weekly_days")
    if weekly_days_value not in (None, ""):
        weekly_days = max(1, min(7, _positive_int(weekly_days_value, default=5)))
    else:
        weekly_days = 5
    hours_per_week = daily_hours * weekly_days
    intensity = "light" if hours_per_week <= 5 else "balanced" if hours_per_week <= 12 else "intensive"
    return daily_hours, weekly_days, hours_per_week, intensity


def _learning_speed_multiplier(value: Any) -> float:
    text = str(value or "").casefold()
    if "fast" in text:
        return 1.25
    if "slow" in text or "steady" in text:
        return 0.78
    return 1.0


def _estimate_phase_weeks(effort_hours: int, hours_per_week: int, learning_speed: Any, min_weeks: int = 1, max_weeks: int = 14) -> int:
    adjusted_capacity = max(1.0, hours_per_week * _learning_speed_multiplier(learning_speed))
    weeks = int((effort_hours + adjusted_capacity - 1) // adjusted_capacity)
    return max(min_weeks, min(max_weeks, weeks))


def _duration_text(weeks: int) -> str:
    return "1 week" if weeks == 1 else f"{weeks} weeks"


def _week_range(start_week: int, duration_weeks: int) -> str:
    end_week = start_week + max(duration_weeks, 1) - 1
    return f"Week {start_week}" if start_week == end_week else f"Weeks {start_week}-{end_week}"


def _build_weekly_study_plan(
    student: Dict[str, Any],
    focus_skills: Sequence[str],
    target_track: str,
) -> List[Dict[str, Any]]:
    daily_hours, weekly_days, hours_per_week, intensity = _study_capacity(student)
    skills = list(focus_skills[: max(3, min(6, weekly_days))])
    if not skills:
        skills = SKILL_DATABASE.get(target_track, SKILL_DATABASE[DEFAULT_CAREER])[:4]

    plan = []
    for index in range(weekly_days):
        skill = skills[index % len(skills)]
        plan.append(
            {
                "day": f"Study Day {index + 1}",
                "hours": daily_hours,
                "focus": skill,
                "activity": "Learn concepts, practice, and record progress evidence.",
            }
        )

    return [
        {
            "intensity": intensity,
            "hours_per_week": hours_per_week,
            "target_track": target_track,
            "days": plan,
        }
    ]


def _build_time_horizon_plan(
    student: Dict[str, Any],
    target_track: str,
    focus_skills: Sequence[str],
    months: int,
) -> Dict[str, Any]:
    _, _, hours_per_week, intensity = _study_capacity(student)
    label = "6-month" if months == 6 else "2-year"
    goal = student.get("goal_6_months") if months == 6 else student.get("goal_2_years")
    skills = list(focus_skills[:6]) or SKILL_DATABASE.get(target_track, [])[:6]
    phase_count = 3 if months == 6 else 4
    phase_span = "2 months" if months == 6 else "6 months"

    phases = []
    for index in range(phase_count):
        phase_skills = skills[index:index + 3] or skills[:3]
        phases.append(
            {
                "phase": f"{label.title()} Phase {index + 1}",
                "duration": phase_span,
                "focus": ", ".join(phase_skills),
                "outcome": _plan_outcome(target_track, goal, index, months),
            }
        )

    return {
        "goal": goal or f"Progress toward {target_track}",
        "target_track": target_track,
        "study_intensity": intensity,
        "hours_per_week": hours_per_week,
        "phases": phases,
    }


def _plan_outcome(target_track: str, goal: Any, index: int, months: int) -> str:
    if months == 6:
        outcomes = [
            "Close foundation gaps and stabilize weekly study habits.",
            "Build or improve portfolio evidence.",
            "Prepare applications, interviews, or the next academic semester.",
        ]
    else:
        outcomes = [
            "Build a strong foundation and portfolio baseline.",
            "Gain internship or production-like project experience.",
            "Specialize in the most relevant tools for the target path.",
            "Reach job-ready confidence for the chosen market direction.",
        ]
    return outcomes[min(index, len(outcomes) - 1)]


def _recommended_projects_for_student(
    student: Dict[str, Any],
    target_track: str,
    missing_skills: Sequence[str],
) -> List[Dict[str, Any]]:
    existing_projects = _meaningful_list(student.get("projects"))
    templates = PROJECTS_BY_CAREER.get(target_track, PROJECTS_BY_CAREER[DEFAULT_CAREER])
    difficulty = "Beginner" if not existing_projects else "Intermediate"
    skills = list(missing_skills[:4]) or SKILL_DATABASE.get(target_track, [])[:4]
    return [
        {
            "project_name": project,
            "difficulty": difficulty if index == 0 else "Intermediate",
            "skills_targeted": skills,
            "reason": "Starts with beginner evidence because no project was selected."
            if not existing_projects and index == 0
            else f"Builds practical proof for {target_track}.",
        }
        for index, project in enumerate(templates[:3])
    ]


def _graduation_urgency(student: Dict[str, Any]) -> str:
    try:
        grad_year = int(student.get("grad_year") or student.get("graduation_year") or 2026)
    except (TypeError, ValueError):
        grad_year = 2026
    academic_year = str(student.get("academic_year") or "").casefold()
    if academic_year in {"fourth year", "graduated"} or grad_year <= 2026:
        return "High urgency - prioritize portfolio, internship, and job preparation."
    if academic_year == "third year" or grad_year == 2027:
        return "Medium urgency - balance academic improvement with portfolio projects."
    return "Early-stage urgency - focus on foundations and consistent study habits."


def _build_interactive_academic_planner(
    student: Dict[str, Any],
    target_track: str,
    missing_skills: Sequence[str],
    course_items: Sequence[Dict[str, Any]],
    weekly_study_plan: Sequence[Dict[str, Any]],
    progress_metrics: Dict[str, int],
) -> Dict[str, Any]:
    completed = _meaningful_list(student.get("completed_courses"))
    major_grade_summary = student.get("major_course_grade_summary") or student.get("major_course_grades")
    weak_grades = _grade_summary_score(major_grade_summary) < 50
    course_priority = [
        {
            "course": course.get("course_name"),
            "priority": course.get("match_percentage"),
            "reason": course.get("reason"),
            "phase": "Foundation" if index < 2 else "Core Skills" if index < 5 else "Advanced Growth",
        }
        for index, course in enumerate(course_items[:8])
    ]

    missing_academic = []
    for skill in missing_skills[:6]:
        missing_academic.append(f"Academic or practical foundation for {skill}")
    if weak_grades:
        missing_academic.append("Major course grade recovery and focused revision")
    if _gpa_score(student) < 65:
        missing_academic.append("GPA improvement plan")

    checklist = [
        "Confirm target career path",
        "Review GPA and major course weakness areas",
        "Complete priority courses linked to missing skills",
        "Build one roadmap project",
        "Update progress metrics weekly",
    ]

    return {
        "recommended_academic_path": f"{student.get('academic_year', 'Current stage')} plan toward {target_track}",
        "recommended_courses_by_phase": {
            "Foundation": course_priority[:2],
            "Core Skills": course_priority[2:5],
            "Projects": course_priority[5:8],
        },
        "missing_academic_requirements": missing_academic,
        "academic_readiness_score": progress_metrics.get("academic_readiness", _gpa_score(student)),
        "weekly_study_schedule": list(weekly_study_plan),
        "semester_improvement_plan": [
            "Use the first two weeks to review weak foundations.",
            "Dedicate one weekly session to GPA recovery or major-course revision.",
            "Connect every completed course to one practical portfolio task.",
        ],
        "course_priority_list": course_priority,
        "progress_tracking_checklist": checklist,
        "completed_courses_connected_to_roadmap": completed[:8],
        "gpa_improvement_suggestions": _gpa_suggestions(student),
        "major_course_grade_signal": major_grade_summary,
        "academic_year_advice": _academic_year_advice(student),
        "graduation_urgency_level": _graduation_urgency(student),
    }


def _gpa_suggestions(student: Dict[str, Any]) -> List[str]:
    gpa_score = _gpa_score(student)
    if gpa_score >= 85:
        return ["Keep academic momentum while investing more time in portfolio and internships."]
    if gpa_score >= 65:
        return ["Protect GPA with consistent weekly review and focus on major course weak spots."]
    return [
        "Create a GPA recovery routine with short daily review blocks.",
        "Prioritize weak major courses before adding advanced career topics.",
    ]


def _academic_year_advice(student: Dict[str, Any]) -> str:
    year = str(student.get("academic_year") or "").casefold()
    if year in {"first year", "year 1"}:
        return "Focus on programming fundamentals, math basics, study habits, and early exploration."
    if year in {"second year", "year 2"}:
        return "Strengthen data structures, databases, teamwork, and small projects."
    if year in {"third year", "year 3"}:
        return "Start portfolio projects, internships, and track-specific skill gaps."
    if year in {"fourth year", "year 4", "graduated"}:
        return "Prioritize portfolio polish, certifications, interview preparation, and applications."
    return "Use the selected academic stage to balance foundations, projects, and career readiness."


def _build_avatar_dashboard_data(
    student: Dict[str, Any],
    progress_metrics: Dict[str, int],
    strengths: Sequence[Dict[str, str]],
    weaknesses: Sequence[Dict[str, str]],
    roadmap: Dict[str, Any],
    interactive_academic_planner: Dict[str, Any],
    technical_skills: Sequence[str],
    learned_skills: Sequence[str],
    missing_skills: Sequence[str],
) -> Dict[str, Any]:
    phases = roadmap.get("phases", [])
    checklist_items = [
        action
        for phase in phases
        for action in _as_list(phase.get("actions"))
    ][:12]
    roadmap_skill_rows = [
        row
        for row in roadmap.get("skill_progress", [])
        if isinstance(row, dict) and str(row.get("name") or "").strip()
    ]
    skill_lights_by_key: Dict[str, Dict[str, Any]] = {}

    def add_skill_light(skill: Any, progress: int, tasks: Sequence[str] | None = None) -> None:
        name = str(skill or "").strip()
        key = _skill_key(name)
        if not key:
            return
        existing = skill_lights_by_key.get(key)
        if not existing:
            skill_lights_by_key[key] = {
                "name": name,
                "progress": _clamp_percent(progress),
                "status": "Learned" if progress >= 100 else "Missing",
                "tasks": list(tasks or [])[:6],
            }
            return
        existing["progress"] = max(int(existing.get("progress") or 0), _clamp_percent(progress))
        existing["status"] = "Learned" if int(existing["progress"]) >= 100 else "Missing"
        existing["tasks"] = _unique([*existing.get("tasks", []), *(tasks or [])])[:6]

    for skill in learned_skills:
        add_skill_light(skill, 100)
    for skill in missing_skills:
        add_skill_light(skill, 0)
    for row in roadmap_skill_rows:
        add_skill_light(row.get("name"), int(row.get("progress") or 0), row.get("tasks") or [])
    for phase in phases:
        for skill in _as_list(phase.get("skills")):
            add_skill_light(skill, 0)

    skill_lights = sorted(
        skill_lights_by_key.values(),
        key=lambda item: (item["status"] == "Learned", str(item["name"]).casefold()),
    )

    return {
        "avatar_payload": student.get("avatar_payload") or student.get("avatar_data") or {},
        "skill_lights": skill_lights,
        "progress_meters": progress_metrics,
        "weakness_indicators": list(weaknesses)[:6],
        "strength_indicators": list(strengths)[:6],
        "checklist_items": checklist_items,
        "completed_roadmap_steps": 0,
        "remaining_roadmap_steps": len(checklist_items),
        "academic_planner_progress": interactive_academic_planner.get("academic_readiness_score", 0),
        "career_readiness_indicators": {
            "career": progress_metrics.get("career_readiness", 0),
            "project": progress_metrics.get("project_readiness", 0),
            "internship": progress_metrics.get("internship_readiness", 0),
        },
        "technical_readiness_indicators": {
            "technical": progress_metrics.get("technical_readiness", 0),
            "certification": progress_metrics.get("certification_readiness", 0),
        },
    }


def _build_strengths(
    target_track: str,
    required_skills: Sequence[str],
    technical_skills: Sequence[str],
    soft_skills: Sequence[str],
) -> List[Dict[str, str]]:
    required_keys = {_skill_key(skill) for skill in required_skills}
    strengths: List[Dict[str, str]] = []
    seen = set()

    def add(name: str, category: str, reason: str, source: str) -> None:
        key = _skill_key(name)
        if not key or key in seen:
            return
        seen.add(key)
        strengths.append(
            {
                "name": name,
                "category": category,
                "reason": reason,
                "source": source,
            }
        )

    for skill in technical_skills:
        if _skill_key(skill) in required_keys:
            add(
                skill,
                "Target skill",
                f"Submitted skill that directly matches the {target_track} requirement set.",
                "student_input",
            )

    for skill in technical_skills:
        if _skill_key(skill) not in required_keys:
            add(
                skill,
                "Supporting skill",
                f"Submitted technical skill that can support {target_track} projects.",
                "student_input",
            )
        if len(strengths) >= 8:
            break

    for skill in soft_skills:
        add(
            skill,
            "Soft skill",
            "Submitted soft skill that supports teamwork, interviews, or project delivery.",
            "student_input",
        )
        if len(strengths) >= 10:
            break

    return strengths


def _build_missing_skill_recommendations(
    target_track: str,
    required_skills: Sequence[str],
    technical_skills: Sequence[str],
    missing_skills: Sequence[str],
    course_items: Sequence[Dict[str, Any]],
    job_matches: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    current_keys = {_skill_key(skill) for skill in technical_skills}
    required_keys = {_skill_key(skill) for skill in required_skills}
    candidates = list(missing_skills)

    evidence = _dataset_evidence_by_skill(candidates)
    items: List[Dict[str, Any]] = []
    for skill in candidates:
        key = _skill_key(skill)
        if not key or key in current_keys:
            continue

        selected_courses = [
            course
            for course in course_items
            if key
            in {
                _skill_key(item)
                for item in (
                    course.get("covers_missing_skills")
                    or course.get("supports_required_skills")
                    or course.get("skills_covered")
                    or []
                )
            }
        ]
        skill_evidence = evidence.get(skill, {})
        score = 70 if key in required_keys else 52
        score += min(18, int(skill_evidence.get("jobs_count", 0)) * 2)
        score += min(10, int(skill_evidence.get("courses_count", 0)))
        reason = (
            f"Required for {target_track} and missing from submitted technical skills."
            if key in required_keys
            else "Appears in matched job requirements and is missing from submitted technical skills."
        )
        items.append(
            {
                "skill": skill,
                "priority_score": min(100, score),
                "reason": reason,
                "courses_available": skill_evidence.get("courses_count", 0),
                "jobs_requesting_skill": skill_evidence.get("jobs_count", 0),
                "course_examples": skill_evidence.get("course_examples", []),
                "job_examples": skill_evidence.get("job_examples", []),
                "selected_courses": [
                    {
                        "course_name": course.get("course_name"),
                        "provider": course.get("provider"),
                        "match_percentage": course.get("match_percentage"),
                    }
                    for course in selected_courses[:3]
                ],
            }
        )

    return sorted(items, key=lambda item: item["priority_score"], reverse=True)[:10]


def _dataset_evidence_by_skill(skills: Sequence[str]) -> Dict[str, Dict[str, Any]]:
    skill_lookup = {_skill_key(skill): skill for skill in skills if _skill_key(skill)}
    evidence = {
        skill: {
            "courses_count": 0,
            "jobs_count": 0,
            "course_examples": [],
            "job_examples": [],
        }
        for skill in skill_lookup.values()
    }
    if not skill_lookup:
        return evidence

    for row in _load_courses():
        row_keys = {_skill_key(skill) for skill in _canonical_skills(row.get("SkillsGained"))}
        for key, skill in skill_lookup.items():
            if key not in row_keys:
                continue
            item = evidence[skill]
            item["courses_count"] += 1
            if len(item["course_examples"]) < 3:
                item["course_examples"].append(_clean_course_title(row.get("CourseTitle")))

    for row in _load_jobs():
        row_keys = {_skill_key(skill) for skill in _canonical_skills(row.get("required_skills"))}
        for key, skill in skill_lookup.items():
            if key not in row_keys:
                continue
            item = evidence[skill]
            item["jobs_count"] += 1
            if len(item["job_examples"]) < 3:
                title = str(row.get("job_title") or "Role").strip()
                company = str(row.get("company") or "Company").strip()
                item["job_examples"].append(f"{title} at {company}")

    return evidence


def _build_recommended_roles(
    role_names: Sequence[str],
    job_matches: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    roles: List[Dict[str, Any]] = []
    for role in role_names:
        related = [job for job in job_matches if job.get("job_title") == role]
        roles.append(
            {
                "role": role,
                "best_match_percentage": max(
                    [int(job.get("match_percentage") or 0) for job in related] or [0]
                ),
                "companies": _unique(job.get("company") for job in related)[:4],
                "source": JOBS_DATASET if related else "no_dataset_row",
            }
        )
    return roles


def _build_target_companies(
    company_names: Sequence[str],
    job_matches: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    companies: List[Dict[str, Any]] = []
    for company in company_names:
        related = [job for job in job_matches if job.get("company") == company]
        companies.append(
            {
                "company": company,
                "best_match_percentage": max(
                    [int(job.get("match_percentage") or 0) for job in related] or [0]
                ),
                "matched_roles": _unique(job.get("job_title") for job in related)[:4],
                "locations": _unique(job.get("location") for job in related)[:4],
                "source": JOBS_DATASET if related else "no_dataset_row",
            }
        )
    return companies


def _build_input_quality(student: Dict[str, Any]) -> Dict[str, Any]:
    required_status = []
    missing_required = []
    for field in REQUIRED_RESULT_INPUTS:
        value = student.get(field)
        provided = _has_value(value)
        required_status.append(
            {
                "field": field,
                "provided": provided,
                "value": _summarize_input_value(value),
            }
        )
        if not provided:
            missing_required.append(field)

    context_fields = [
        "avatar_payload",
        "avatar_data",
        "appearance",
        "gender",
        "height_cm",
        "weight_kg",
        "hair_style",
        "hair_color",
        "eye_color",
        "skin_tone",
        "completed_courses",
        "favorite_subjects",
        "attendance_level",
        "major_course_grade_summary",
        "current_courses",
        "technical_skills",
        "soft_skills",
        "certifications",
        "preferred_learning_platforms",
        "external_courses",
        "preferred_job_roles",
        "internships",
        "internship_experience",
        "volunteering",
        "work_experience_level",
        "projects",
        "interests",
        "favourite_tech",
        "industries_loved",
        "hobbies",
        "problem_solving_preference",
        "creativity_level",
        "learning_style",
        "learning_speed",
        "daily_learning_hours",
        "daily_hours",
        "weekly_days",
        "goal_6_months",
        "goal_2_years",
        "why_this_career",
        "biggest_challenge",
        "preferred_location",
        "target_company",
        "work_type",
    ]
    context_used = [
        {
            "field": field,
            "value": _summarize_input_value(student.get(field)),
        }
        for field in context_fields
        if _has_value(student.get(field))
    ]

    return {
        "required_fields": required_status,
        "missing_required_fields": missing_required,
        "all_required_inputs_present": not missing_required,
        "context_fields_used": context_used,
        "context_fields_used_count": len(context_used),
    }


def _has_value(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, bool):
        return True
    if isinstance(value, (list, tuple, set, dict)):
        return len(value) > 0
    return str(value).strip() != ""


def _summarize_input_value(value: Any) -> Any:
    if isinstance(value, dict):
        return f"{len(value)} item(s)"
    if isinstance(value, (list, tuple, set)):
        items = [str(item) for item in value if str(item).strip()]
        if len(items) <= 3:
            return items
        return items[:3] + [f"+{len(items) - 3} more"]
    return value


def _build_verified_roadmap_links(job_matches: Sequence[Dict[str, Any]]) -> List[Dict[str, str]]:
    links: List[Dict[str, str]] = []
    seen_urls = set()

    for job in job_matches:
        url = str(job.get("url") or "").strip()
        if not url or not job.get("link_verified") or url in seen_urls:
            continue
        seen_urls.add(url)
        links.append(
            {
                "label": job.get("link_label") or f"Open dataset job page for {job.get('job_title', 'matching job')}",
                "url": url,
                "type": job.get("link_type") or "verified job source",
                "source": JOBS_DATASET,
            }
        )
        if len(links) >= 4:
            break

    return links


def repair_digital_twin_links(
    digital_twin: Dict[str, Any],
    result_sections: Dict[str, Any] | None = None,
) -> tuple[Dict[str, Any], Dict[str, Any] | None]:
    """Repair stale saved results so old DB rows never expose broken roadmap links."""
    if not isinstance(digital_twin, dict):
        return digital_twin, result_sections

    job_matches = digital_twin.get("recommended_job_matches") or []
    if isinstance(job_matches, list):
        repaired_jobs = [
            _attach_verified_job_link(job)
            for job in job_matches
            if isinstance(job, dict)
        ]
        digital_twin["recommended_job_matches"] = repaired_jobs
        verified_links = _build_verified_roadmap_links(repaired_jobs)

        roadmap = digital_twin.get("roadmap") or {}
        phases = roadmap.get("phases") or digital_twin.get("roadmap_phases") or []
        for phase in phases:
            if not isinstance(phase, dict):
                continue
            if phase.get("id") == "phase4":
                phase["links"] = verified_links[:2]
            elif phase.get("id") == "phase5":
                phase["links"] = verified_links

        if isinstance(roadmap, dict):
            roadmap["phases"] = phases
            digital_twin["roadmap"] = roadmap
        digital_twin["roadmap_phases"] = phases

        if isinstance(result_sections, dict):
            career_matches = result_sections.get("career_matches")
            if isinstance(career_matches, dict):
                career_matches["job_matches"] = repaired_jobs

    return digital_twin, result_sections


def _mvc_edit_url(field: str, student_id: Any = "") -> str:
    base = os.environ.get("MVC_BASE_URL", "http://localhost:5000").rstrip("/")
    query = f"field={quote_plus(str(field or ''))}&returnPhase0=true"
    if student_id:
        query += f"&editStudentId={quote_plus(str(student_id))}"
    return f"{base}/Student/Create?{query}"


def _phase0_confirmation_items(
    student: Dict[str, Any],
    target_track: str,
    technical_skills: Sequence[str],
    daily_hours: int,
    weekly_days: int,
    learning_speed: Any,
) -> List[Dict[str, str]]:
    def joined(values: Any) -> str:
        items = _meaningful_list(values)
        return ", ".join(items) if items else "Not provided"

    selected_direction = (
        _meaningful_list(student.get("preferred_job_roles"))
        or _meaningful_list(student.get("desired_job_role"))
        or ["Not provided"]
    )[0]

    return [
        {"label": "Full Name", "value": student.get("full_name") or student.get("name") or "Not provided", "edit_field": "FullName"},
        {"label": "Email", "value": student.get("email") or "Not provided", "edit_field": "Email"},
        {"label": "Date of Birth", "value": student.get("date_of_birth") or "Not provided", "edit_field": "DateOfBirth"},
        {"label": "Place of Birth", "value": student.get("place_of_birth") or "Not provided", "edit_field": "PlaceOfBirth"},
        {"label": "Residence", "value": student.get("current_residence") or "Not provided", "edit_field": "CurrentResidence"},
        {"label": "Nationality", "value": student.get("nationality") or "Not provided", "edit_field": "Nationality"},
        {"label": "Phone Number", "value": student.get("phone_number") or student.get("phone") or "Not provided", "edit_field": "PhoneNumber"},
        {"label": "Address", "value": student.get("address") or "Not provided", "edit_field": "Address"},
        {"label": "City / Governorate", "value": student.get("city_governorate") or "Not provided", "edit_field": "CityGovernorate"},
        {"label": "Country", "value": student.get("country") or "Not provided", "edit_field": "Country"},
        {"label": "University", "value": student.get("university") or "October 6th University", "edit_field": "University"},
        {"label": "Department", "value": student.get("department") or "Not provided", "edit_field": "Department"},
        {"label": "Academic Year", "value": student.get("academic_year") or student.get("academic_level") or "Not provided", "edit_field": "AcademicYear"},
        {"label": "GPA", "value": str(student.get("gpa", "Not provided")), "edit_field": "GPA"},
        {"label": "Learned Skills", "value": joined(technical_skills), "edit_field": "ProgrammingLanguages"},
        {"label": "Career", "value": target_track, "edit_field": "DesiredCareerPath"},
        {"label": "Direction", "value": selected_direction, "edit_field": "PreferredJobRoles"},
        {"label": "Daily Study Hours", "value": str(daily_hours), "edit_field": "DailyLearningHours"},
        {"label": "Days per Week", "value": str(weekly_days), "edit_field": "DaysPerWeek"},
        {"label": "Learning Speed", "value": str(learning_speed or "Normal"), "edit_field": "LearningSpeed"},
    ]


def _attach_edit_urls(items: Sequence[Dict[str, str]], student_id: Any = "") -> List[Dict[str, str]]:
    return [
        {
            **item,
            "edit_url": _mvc_edit_url(item.get("edit_field", ""), student_id),
        }
        for item in items
    ]


def _skill_practice_tasks(skills: Sequence[str], target_track: str, task_count: int, level: str = "foundation") -> List[str]:
    tasks: List[str] = []
    exercise_count = 8 if level == "foundation" else 6
    for skill in list(skills)[:task_count]:
        tasks.append(f"Complete {exercise_count} focused practice exercises for {skill} related to {target_track}.")
        if level != "foundation":
            tasks.append(f"Add one small {skill} example to your roadmap notes or portfolio folder.")
    return tasks[: max(task_count, 1) * (2 if level != "foundation" else 1)]


def _build_roadmap(
    student: Dict[str, Any],
    target_track: str,
    required_skills: Sequence[str],
    missing_skills: Sequence[str],
    technical_skills: Sequence[str],
    course_items: Sequence[Dict[str, Any]],
    job_matches: Sequence[Dict[str, Any]],
    recommended_certifications: Sequence[str],
    career_probabilities: Dict[str, float],
) -> Dict[str, Any]:
    daily_hours, weekly_days, hours_per_week, _ = _study_capacity(student)
    focus_skills = list(missing_skills) if missing_skills else list(required_skills[:5])
    advanced_focus_skills = ADVANCED_SKILL_FOCUS_BY_CAREER.get(
        target_track,
        ADVANCED_SKILL_FOCUS_BY_CAREER[DEFAULT_CAREER],
    )
    target_skill_keys = {_skill_key(skill) for skill in list(required_skills) + list(advanced_focus_skills)}
    job_gap_skills = _unique(
        skill
        for job in job_matches
        for skill in job.get("missing_skills", [])
        if _skill_key(skill) in target_skill_keys
    )

    def without_used(candidates: Sequence[str], used_keys: set[str]) -> List[str]:
        return _unique(skill for skill in candidates if _skill_key(skill) not in used_keys)

    foundation_skills = _unique(focus_skills[:3] or required_skills[:3])[:3]
    foundation_keys = {_skill_key(skill) for skill in foundation_skills}
    build_candidates = list(focus_skills[3:]) + list(required_skills) + job_gap_skills
    build_skills = without_used(build_candidates, foundation_keys)[:3]
    build_keys = foundation_keys.union(_skill_key(skill) for skill in build_skills)
    advanced_candidates = list(focus_skills[6:]) + job_gap_skills + list(advanced_focus_skills) + list(required_skills)
    advanced_skills = without_used(advanced_candidates, build_keys)[:3]
    if not advanced_skills:
        advanced_skills = _unique(advanced_focus_skills)[:3]
    prep_skill_candidates = job_gap_skills + list(required_skills) + list(advanced_focus_skills)
    prep_skills = without_used(prep_skill_candidates, set())[:4] or _unique(list(required_skills) + list(advanced_focus_skills))[:4]
    growth_skills = without_used(job_gap_skills + list(advanced_focus_skills) + list(required_skills), build_keys)[:6] or advanced_skills
    projects = PROJECTS_BY_CAREER.get(target_track, PROJECTS_BY_CAREER[DEFAULT_CAREER])

    job_links = _build_verified_roadmap_links(job_matches)
    learning_speed = student.get("learning_speed") or "Normal"
    foundation_weeks = _estimate_phase_weeks(22 + len(foundation_skills) * 8, hours_per_week, learning_speed, min_weeks=2)
    core_weeks = _estimate_phase_weeks(30 + len(build_skills) * 10, hours_per_week, learning_speed, min_weeks=3)
    project_weeks = _estimate_phase_weeks(38 + len(advanced_skills) * 8, hours_per_week, learning_speed, min_weeks=4)
    prep_weeks = _estimate_phase_weeks(24 + len(recommended_certifications) * 5, hours_per_week, learning_speed, min_weeks=2, max_weeks=8)
    growth_skill_count = len(growth_skills)
    growth_weeks = _estimate_phase_weeks(24 + growth_skill_count * 6, hours_per_week, learning_speed, min_weeks=2, max_weeks=10)
    week_cursor = 1

    def next_window(duration_weeks: int) -> tuple[str, str]:
        nonlocal week_cursor
        subtitle = _week_range(week_cursor, duration_weeks)
        duration = _duration_text(duration_weeks)
        week_cursor += duration_weeks
        return subtitle, duration

    phase1_subtitle, phase1_duration = next_window(foundation_weeks)
    phase2_subtitle, phase2_duration = next_window(core_weeks)
    phase3_subtitle, phase3_duration = next_window(project_weeks)
    phase4_subtitle, phase4_duration = next_window(prep_weeks)
    phase5_subtitle, phase5_duration = next_window(growth_weeks)
    university = student.get("university") or "October 6th University"
    confirmation_items = _attach_edit_urls(
        _phase0_confirmation_items(
            student=student,
            target_track=target_track,
            technical_skills=technical_skills,
            daily_hours=daily_hours,
            weekly_days=weekly_days,
            learning_speed=learning_speed,
        ),
        student.get("student_id"),
    )
    foundation_tasks = _skill_practice_tasks(foundation_skills, target_track, task_count=3, level="foundation")
    core_tasks = _skill_practice_tasks(build_skills, target_track, task_count=3, level="core")
    advanced_tasks = _skill_practice_tasks(advanced_skills, target_track, task_count=3, level="advanced")

    phases = [
        {
            "id": "phase0",
            "tag": "Profile Confirmation",
            "title": "Phase 0 - Confirm Student Information",
            "subtitle": "Before roadmap starts",
            "duration": "1 review session",
            "summary": "Review the submitted profile and confirm it before starting the generated roadmap.",
            "description": (
                "This phase freezes the submitted data for the current result. "
                "Use the edit option before confirming if any personal, academic, career, skill, or photo information is incorrect."
            ),
            "skills": [],
            "confirmation_items": confirmation_items,
            "courses": [],
            "projects": [],
            "actions": [],
            "why": "Confirming these fields locks the current profile for this result and unlocks the generated roadmap.",
            "links": [],
        },
        {
            "id": "phase1",
            "tag": "Foundation",
            "title": "Phase 1 - Foundation",
            "subtitle": phase1_subtitle,
            "duration": phase1_duration,
            "summary": f"Confirm the student's direction and build the first foundations for {target_track}.",
            "description": (
                f"This roadmap uses {student.get('department', 'the selected department')}, "
                f"{student.get('academic_year', 'academic stage')}, GPA {student.get('gpa', 'N/A')}, "
                f"languages, current skills, career preferences, {daily_hours} daily hour(s), "
                f"{weekly_days} day(s) per week, and {learning_speed} learning speed to target {target_track}."
            ),
            "skills": foundation_skills[:3],
            "courses": _courses_for_skills(course_items, foundation_skills, count=3),
            "projects": projects[:1],
            "actions": foundation_tasks
            + [
                f"Create a {target_track} study notebook and write one short summary for each foundation skill.",
                "Create a GitHub repository for roadmap practice and upload the first practice file.",
            ],
            "why": "The roadmap starts from the submitted payload, then connects skills to local courses and jobs.",
            "links": [],
        },
        {
            "id": "phase2",
            "tag": "Core Skills",
            "title": "Phase 2 - Core Skills",
            "subtitle": phase2_subtitle,
            "duration": phase2_duration,
            "summary": "Move from fundamentals into the tools used by matching courses and jobs.",
            "description": f"Strengthen {target_track} with the next priority skills.",
            "skills": build_skills,
            "courses": _courses_for_skills(course_items, build_skills, count=3),
            "projects": projects[1:2],
            "actions": core_tasks
            + [
                f"Build one mini feature that uses at least two {target_track} core skills.",
                "Write a short README explaining the inputs, outputs, setup steps, and skills used.",
            ],
            "why": "This phase connects the AI gap analysis with real course rows from the courses dataset.",
            "links": [],
        },
        {
            "id": "phase3",
            "tag": "Projects",
            "title": "Phase 3 - Projects",
            "subtitle": phase3_subtitle,
            "duration": phase3_duration,
            "summary": "Turn the learned skills into visible work that supports job matching.",
            "description": "Build projects that make the student's profile stronger than a course-only profile.",
            "skills": advanced_skills,
            "courses": _courses_for_skills(course_items, advanced_skills, count=2),
            "projects": projects,
            "actions": advanced_tasks
            + [
                "Publish one portfolio project with README, screenshots, and setup steps.",
                "Add a skills-used section to the project README and list the roadmap skills practiced.",
            ],
            "why": "Jobs rarely match from course names alone; projects prove the skills in the roadmap.",
            "links": [],
        },
        {
            "id": "phase4",
            "tag": "Internship / Job Preparation",
            "title": "Phase 4 - Internship / Job Preparation",
            "subtitle": phase4_subtitle,
            "duration": phase4_duration,
            "summary": "Prepare applications, interviews, certifications, and internship readiness.",
            "description": "Use the matched companies, job requirements, and certification signals to prepare for market entry.",
            "skills": prep_skills,
            "courses": list(course_items[:3]),
            "projects": projects[-1:],
            "actions": [
                f"Prepare a one-page CV focused on {target_track} projects, courses, and skills.",
                "Complete one mock interview practice set for the highest-priority missing skill.",
                "Apply to two internship or junior-role listings that match the roadmap skills.",
            ],
            "why": "The certification list is extracted from matching job records when available.",
            "links": job_links[:2],
        },
        {
            "id": "phase5",
            "tag": "Advanced Growth",
            "title": "Phase 5 - Advanced Growth",
            "subtitle": phase5_subtitle,
            "duration": phase5_duration,
            "summary": "Deepen the final missing skills and launch into roles or advanced study.",
            "description": "Use the matched companies, job requirements, and remaining gaps as the final checklist.",
            "skills": growth_skills,
            "courses": [],
            "projects": [],
            "actions": [
                "Complete one advanced practice set for each remaining job-skill gap.",
                "Update the portfolio homepage with the strongest roadmap project and target role.",
                "Track two weekly applications or advanced-learning sessions with role, company, skill gap, and feedback notes.",
            ],
            "why": "This phase is built from the job dataset, preferred location/company when provided, and the student's current skills.",
            "links": job_links,
        },
    ]

    for phase in phases[1:]:
        phase["summary"] = ""
        phase["description"] = ""
        phase["why"] = ""

    return {
        "student_id": student.get("student_id"),
        "career_path": target_track,
        "hours_per_week": hours_per_week,
        "daily_hours": daily_hours,
        "days_per_week": weekly_days,
        "learning_speed": learning_speed,
        "duration_basis": (
            f"Durations use {daily_hours} daily hour(s), {weekly_days} day(s) per week, "
            f"and {learning_speed} learning speed."
        ),
        "required_skills": list(required_skills),
        "missing_skills": list(missing_skills),
        "branch_tracks": _build_branch_tracks(career_probabilities),
        "phases": phases,
        "summary": {
            "goal_6_months": student.get("goal_6_months") or "Complete the first career-ready roadmap",
            "goal_2_years": student.get("goal_2_years") or "Reach a strong junior-to-mid market profile",
            "why_this_career": student.get("why_this_career") or f"Selected as the student's target career: {target_track}",
        },
    }


def _courses_for_skills(
    course_items: Sequence[Dict[str, Any]],
    skills: Sequence[str],
    count: int,
) -> List[Dict[str, Any]]:
    if not course_items:
        return []
    skill_keys = {_skill_key(skill) for skill in skills}
    matched = []
    fallback = []
    for course in course_items:
        covered = course.get("covers_missing_skills") or course.get("supports_required_skills") or []
        covered_keys = {_skill_key(skill) for skill in covered}
        if skill_keys and skill_keys.intersection(covered_keys):
            matched.append(course)
        else:
            fallback.append(course)
    return list((matched + fallback)[:count])


def _build_branch_tracks(career_probabilities: Dict[str, float]) -> List[Dict[str, Any]]:
    branches = []
    for index, (track, probability) in enumerate(
        sorted(career_probabilities.items(), key=lambda item: item[1], reverse=True)[:5]
    ):
        required = SKILL_DATABASE.get(track, [])
        branches.append(
            {
                "id": f"branch{index}",
                "tag": "Career Branch",
                "title": track,
                "subtitle": f"{round(probability * 100)}% profile fit",
                "duration": "Alternative path",
                "summary": f"Alternative career branch based on skill overlap and the selected target.",
                "description": f"{track} requires {', '.join(required[:4])}.",
                "skills": required[:6],
                "courses": [],
                "projects": PROJECTS_BY_CAREER.get(track, [])[:2],
                "actions": [
                    "Write a two-column comparison between this branch and the selected career goal.",
                    "Build one tiny practice artifact using the first listed branch skill.",
                ],
                "why": "Branch scores come from the same skill database used by the AI analysis.",
                "links": [],
            }
        )
    return branches


def _positive_int(value: Any, default: int) -> int:
    try:
        number = int(value)
        return number if number > 0 else default
    except (TypeError, ValueError):
        return default


def _calculate_career_probabilities(
    target_track: str,
    technical_skills: Sequence[str],
    interests: Sequence[str],
) -> Dict[str, float]:
    current_keys = {_skill_key(skill) for skill in technical_skills}
    interest_text = " ".join(interests).casefold()
    scores: Dict[str, float] = {}

    for track, required in SKILL_DATABASE.items():
        required_keys = {_skill_key(skill) for skill in required}
        overlap = len(current_keys.intersection(required_keys))
        overlap_score = (overlap / max(len(required_keys), 1)) * 60
        desired_bonus = 30 if track == target_track else 0
        interest_bonus = 0
        if any(term in interest_text for term in ROLE_TERMS_BY_CAREER.get(track, [])):
            interest_bonus = 8
        scores[track] = 5 + overlap_score + desired_bonus + interest_bonus

    total = sum(scores.values()) or 1
    return {track: round(score / total, 3) for track, score in scores.items()}


def _build_skill_scores(required_skills: Sequence[str], technical_skills: Sequence[str]) -> Dict[str, int]:
    current_keys = {_skill_key(skill) for skill in technical_skills}
    scores = {}
    for skill in required_skills:
        scores[skill] = 85 if _skill_key(skill) in current_keys else 25
    for skill in technical_skills:
        if skill not in scores:
            scores[skill] = 78
    return scores


def _fallback_course_items(target_track: str, missing_skills: Sequence[str], limit: int) -> List[Dict[str, Any]]:
    skills = list(missing_skills) or SKILL_DATABASE.get(target_track, [])[:3]
    fallback = [
        {
            "course_name": f"{target_track} Fundamentals",
            "provider": "Internal Roadmap",
            "level": "Beginner",
            "track": target_track,
            "skills_covered": skills,
            "covers_missing_skills": skills[:3],
            "supports_required_skills": skills[:3],
            "match_percentage": 60,
            "reason": "Fallback course because the courses dataset was unavailable.",
            "source": "fallback",
            "url": "",
        }
    ]
    return fallback[:limit]


def _fallback_job_roles(track: str) -> List[str]:
    return {
        "Software Development": ["Junior Software Engineer", "Backend Developer"],
        "Artificial Intelligence": ["Junior Machine Learning Engineer", "Junior AI Researcher"],
        "Cloud Computing": ["Junior DevOps Engineer", "Cloud Engineer"],
        "Cybersecurity": ["Junior Cybersecurity Analyst", "SOC Analyst"],
        "Data Science": ["Junior Data Analyst", "Junior Data Scientist"],
        "Networks": ["Junior Network Engineer", "Systems Administrator"],
        "UI/UX Design": ["Junior UI Designer", "Junior UX Designer"],
        "Information Systems": ["Junior Business Analyst", "Systems Analyst"],
        "Database Administration": ["Junior Database Administrator", "SQL Developer"],
        "Game Development": ["Junior Unity Developer", "Game Tester"],
    }.get(track, ["Junior Developer"])


def _fallback_companies(track: str) -> List[str]:
    return {
        "Software Development": ["NileSoft", "TechSol Egypt", "Instabug"],
        "Artificial Intelligence": ["Pharos AI", "SmartData Labs", "Microsoft"],
        "Cloud Computing": ["CloudWorks Egypt", "AWS", "CairoCloud"],
        "Cybersecurity": ["Deltabyte", "Giza Networks", "TechSol Egypt"],
        "Data Science": ["SmartData Labs", "NileSoft", "Vodafone"],
        "Networks": ["Giza Networks", "Cisco", "Nokia"],
        "UI/UX Design": ["Robusta Studio", "NileSoft", "Vodafone"],
        "Information Systems": ["IBM", "NileSoft", "Vodafone"],
        "Database Administration": ["Oracle", "Microsoft", "NileSoft"],
        "Game Development": ["Instabug", "Gameball", "Robusta Studio"],
    }.get(track, ["Tech companies in Egypt"])

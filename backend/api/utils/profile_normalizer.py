import re
from typing import Any, Dict, Iterable, List

from backend.api.utils.career_role_normalizer import (
    DEFAULT_CAREER,
    is_official_career,
    normalize_career,
    normalize_roles,
    role_parent_career,
)

SKILL_ALIASES = {
    "js": "JavaScript",
    "javascript": "JavaScript",
    "node": "Node.js",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "reactjs": "React",
    "react.js": "React",
    "ml": "Machine Learning",
    "machine learning": "Machine Learning",
    "ai": "Artificial Intelligence",
    "sql": "SQL",
    "oop": "OOP",
    "git": "Git / GitHub",
    "github": "Git / GitHub",
    "aws": "AWS",
    "azure": "Azure",
}


def _split_items(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, list):
        raw_items = value
    elif isinstance(value, tuple) or isinstance(value, set):
        raw_items = list(value)
    else:
        raw = str(value)
        raw = raw.replace("\u060c", ",")
        raw = re.sub(r"[\u200B\u200C\uFEFF]", "", raw)
        raw_items = re.split(r"[,;\n|]+", raw)

    items = []
    for item in raw_items:
        text = re.sub(r"\s+", " ", str(item)).strip()
        if text:
            items.append(text)
    return items


def _dedupe(items: Iterable[str]) -> List[str]:
    seen = set()
    out = []
    for item in items:
        key = item.casefold()
        if key not in seen:
            seen.add(key)
            out.append(item)
    return out


def _normalize_skill(skill: str) -> str:
    key = skill.strip().casefold()
    return SKILL_ALIASES.get(key, skill.strip())


def _normalize_track(track: Any, fallback: str = DEFAULT_CAREER) -> str:
    return normalize_career(track, fallback=fallback)


def _is_blocked_country_value(value: Any) -> bool:
    text = str(value or "").strip().casefold()
    return text in {"israel", "il", "+972"} or text.startswith("+972")


def _sanitize_blocked_country_fields(payload: Dict[str, Any]) -> None:
    for value_key, code_key in (
        ("country", "country_code"),
        ("current_residence", "current_residence_code"),
        ("nationality", "nationality_code"),
    ):
        if _is_blocked_country_value(payload.get(value_key)) or _is_blocked_country_value(payload.get(code_key)):
            payload[value_key] = None
            payload[code_key] = None

    if _is_blocked_country_value(payload.get("phone_country_iso")):
        payload["phone_country_iso"] = None
        payload["phone_country_dial_code"] = None
    if (
        _is_blocked_country_value(payload.get("phone_country_dial_code"))
        or _is_blocked_country_value(payload.get("phone_number"))
        or _is_blocked_country_value(payload.get("phone"))
    ):
        payload["phone_country_iso"] = None
        payload["phone_country_dial_code"] = None
        payload["phone_number"] = None
        payload["phone"] = None
    if _is_blocked_country_value(payload.get("preferred_location")):
        payload["preferred_location"] = None


def normalize_student_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Normalize raw form data into one consistent student profile shape."""
    normalized = dict(payload)
    _sanitize_blocked_country_fields(normalized)

    list_fields = [
        "completed_courses",
        "current_courses",
        "core_subjects_taken",
        "core_subjects_missing",
        "favorite_subjects",
        "electives_taken",
        "technical_skills",
        "soft_skills",
        "languages",
        "certifications",
        "preferred_learning_platforms",
        "external_courses",
        "internships",
        "hackathons",
        "clubs",
        "volunteer_work",
        "projects",
        "preferred_job_roles",
        "interests",
        "interests_and_hobbies",
        "favourite_tech",
        "industries_loved",
        "hobbies",
    ]
    for field in list_fields:
        normalized[field] = _dedupe(_split_items(normalized.get(field)))

    normalized["completed_grades"] = _split_items(normalized.get("completed_grades"))
    normalized["language_levels"] = _split_items(normalized.get("language_levels"))

    language_level_map = normalized.get("language_level_map")
    if isinstance(language_level_map, dict):
        normalized["language_level_map"] = {
            str(language).strip(): str(level).strip()
            for language, level in language_level_map.items()
            if str(language).strip() and str(level).strip()
        }
    else:
        normalized["language_level_map"] = {}

    if normalized.get("preferred_learning_platforms") and not normalized.get("external_courses"):
        normalized["external_courses"] = list(normalized["preferred_learning_platforms"])

    skill_groups = normalized.get("technical_skill_groups")
    if isinstance(skill_groups, dict) and not normalized.get("technical_skills"):
        grouped_skills: List[str] = []
        for values in skill_groups.values():
            grouped_skills.extend(_split_items(values))
        normalized["technical_skills"] = _dedupe(grouped_skills)

    normalized["technical_skills"] = _dedupe(
        _normalize_skill(skill)
        for skill in normalized["technical_skills"]
        if str(skill).strip().casefold() != "none"
    )

    normalized["soft_skills"] = _dedupe(
        str(skill).strip()
        for skill in normalized["soft_skills"]
        if str(skill).strip() and str(skill).strip().casefold() != "none"
    )

    normalized["favourite_tech"] = _dedupe(
        [_normalize_skill(skill) for skill in normalized["favourite_tech"]]
        or normalized["technical_skills"][:5]
    )

    combined_interests = normalized["interests_and_hobbies"] or normalized["interests"]
    normalized["interests_and_hobbies"] = _dedupe(combined_interests + normalized["hobbies"])
    normalized["interests"] = _dedupe(
        normalized["interests_and_hobbies"]
        + normalized["industries_loved"]
        + normalized["favourite_tech"]
    )
    normalized["hobbies"] = _dedupe(normalized["hobbies"])

    role_candidates = normalized.get("preferred_job_roles") or [
        normalized.get("desired_job_role") or normalized.get("dream_job")
    ]
    raw_career = normalized.get("desired_career_path")
    role_parent = next((role_parent_career(role) for role in role_candidates if role_parent_career(role)), "")
    normalized["desired_career_path"] = (
        role_parent
        if role_parent and not is_official_career(raw_career)
        else _normalize_track(raw_career)
    )
    normalized["preferred_track"] = normalized["desired_career_path"]
    normalized["preferred_job_roles"] = normalize_roles(
        role_candidates,
        normalized["desired_career_path"],
    )
    normalized["desired_job_role"] = (
        normalized["preferred_job_roles"][0]
        if normalized["preferred_job_roles"]
        else ""
    )
    normalized["dream_job"] = normalized.get("dream_job") or normalized["desired_job_role"]

    if not normalized.get("major_course_grades"):
        normalized["major_course_grades"] = {
            course: grade
            for course, grade in zip(
                normalized["completed_courses"], normalized["completed_grades"]
            )
            if course and grade
        }

    for key in ["daily_hours", "weekly_days", "grad_year"]:
        if normalized.get(key) in ("", None):
            normalized[key] = None

    if normalized.get("daily_learning_hours") not in ("", None):
        normalized["daily_hours"] = normalized.get("daily_learning_hours")

    if normalized.get("weekly_days") not in ("", None):
        try:
            normalized["weekly_days"] = min(7, max(1, int(normalized["weekly_days"])))
        except (TypeError, ValueError):
            normalized["weekly_days"] = None

    if not isinstance(normalized.get("avatar_payload"), dict):
        normalized["avatar_payload"] = {}
    if not normalized["avatar_payload"]:
        normalized["avatar_payload"] = {
            "student_photo": normalized.get("student_photo") or {},
            "gender": normalized.get("gender"),
            "height_cm": normalized.get("height_cm"),
            "weight_kg": normalized.get("weight_kg"),
            "hair_style": normalized.get("hair_style"),
            "hair_color": normalized.get("hair_color"),
            "eye_color": normalized.get("eye_color"),
            "skin_tone": normalized.get("skin_tone"),
        }

    if normalized.get("height_cm") in ("", None) and normalized.get("height_meters") not in ("", None):
        try:
            normalized["height_cm"] = round(float(normalized["height_meters"]) * 100, 1)
        except (TypeError, ValueError):
            normalized["height_cm"] = None
    normalized.pop("height_meters", None)
    if isinstance(normalized.get("avatar_payload"), dict):
        normalized["avatar_payload"].pop("height_meters", None)
        normalized["avatar_payload"]["height_cm"] = normalized.get("height_cm")

    try:
        gpa = round(float(normalized.get("gpa") or 0), 2)
        normalized["gpa"] = min(4.0, max(0.0, gpa))
    except (TypeError, ValueError):
        normalized["gpa"] = 0.0

    return normalized

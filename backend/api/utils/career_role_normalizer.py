from __future__ import annotations

import re
from typing import Any, Dict, Iterable, List

from backend.rules.role_skills import ROLE_SKILLS


DEFAULT_CAREER = "Software Development"
OFFICIAL_CAREER_TRACKS: List[str] = list(ROLE_SKILLS.keys())
OFFICIAL_ROLES_BY_CAREER: Dict[str, List[str]] = {
    career: list(roles.keys())
    for career, roles in ROLE_SKILLS.items()
}


def _key(value: Any) -> str:
    return re.sub(r"[^a-z0-9#+]+", "", str(value or "").casefold())


def _words(value: Any) -> str:
    text = re.sub(r"[/_-]+", " ", str(value or "").casefold())
    return re.sub(r"\s+", " ", text).strip()


CAREER_KEYS = {_key(career): career for career in OFFICIAL_CAREER_TRACKS}
ROLE_TO_CAREER = {
    _key(role): career
    for career, roles in OFFICIAL_ROLES_BY_CAREER.items()
    for role in roles
}
ROLE_KEYS = {
    _key(role): role
    for roles in OFFICIAL_ROLES_BY_CAREER.values()
    for role in roles
}


CAREER_ALIASES = {
    "ai": "Artificial Intelligence",
    "aiengineer": "Artificial Intelligence",
    "aimachinelearning": "Artificial Intelligence",
    "artificialintelligenceengineer": "Artificial Intelligence",
    "machinelearning": "Artificial Intelligence",
    "machinelearningengineer": "Artificial Intelligence",
    "deeplearningengineer": "Artificial Intelligence",
    "computervisionengineer": "Artificial Intelligence",
    "nlpengineer": "Artificial Intelligence",
    "airesearchassistant": "Artificial Intelligence",
    "software": "Software Development",
    "softwareengineering": "Software Development",
    "softwareengineer": "Software Development",
    "softwaredeveloper": "Software Development",
    "developer": "Software Development",
    "backend": "Software Development",
    "backenddeveloper": "Software Development",
    "frontend": "Software Development",
    "frontenddeveloper": "Software Development",
    "fullstack": "Software Development",
    "fullstackdeveloper": "Software Development",
    "mobileappdeveloper": "Software Development",
    "desktopapplicationdeveloper": "Software Development",
    "softwaretester": "Software Development",
    "softwaretesterqa": "Software Development",
    "qaengineer": "Software Development",
    "web": "Software Development",
    "webdevelopment": "Software Development",
    "webappdevelopment": "Software Development",
    "webapplicationdevelopment": "Software Development",
    "data": "Data Science",
    "dataanalysis": "Data Science",
    "datascientist": "Data Science",
    "dataanalyst": "Data Science",
    "businessintelligenceanalyst": "Data Science",
    "dataengineer": "Data Science",
    "machinelearninganalyst": "Data Science",
    "cyber": "Cybersecurity",
    "cybersecurityspecialist": "Cybersecurity",
    "cybersecurityanalyst": "Cybersecurity",
    "security": "Cybersecurity",
    "socanalyst": "Cybersecurity",
    "penetrationtester": "Cybersecurity",
    "securityengineer": "Cybersecurity",
    "network": "Networks",
    "networking": "Networks",
    "networkengineer": "Networks",
    "networkadministrator": "Networks",
    "networksecurityengineer": "Networks",
    "cloudnetworkengineer": "Networks",
    "technicalsupportnetworkspecialist": "Networks",
    "cloud": "Cloud Computing",
    "clouddevops": "Cloud Computing",
    "cloudengineer": "Cloud Computing",
    "devopsengineer": "Cloud Computing",
    "sre": "Cloud Computing",
    "sitereliabilityengineerassistant": "Cloud Computing",
    "uiux": "UI/UX Design",
    "uiuxdesign": "UI/UX Design",
    "uiuxdesigner": "UI/UX Design",
    "uidesigner": "UI/UX Design",
    "uxdesigner": "UI/UX Design",
    "productdesigner": "UI/UX Design",
    "uxresearcher": "UI/UX Design",
    "frontenduideveloper": "UI/UX Design",
    "informationsystem": "Information Systems",
    "informationsystems": "Information Systems",
    "businessanalyst": "Information Systems",
    "systemsanalyst": "Information Systems",
    "erpspecialist": "Information Systems",
    "itprojectcoordinator": "Information Systems",
    "itconsultantassistant": "Information Systems",
    "database": "Database Administration",
    "databases": "Database Administration",
    "databaseadministration": "Database Administration",
    "databaseadministrator": "Database Administration",
    "sqldeveloper": "Database Administration",
    "datawarehousedeveloper": "Database Administration",
    "databasesecurityassistant": "Database Administration",
    "databaseperformanceanalyst": "Database Administration",
    "gamedevelopment": "Game Development",
    "gamedeveloper": "Game Development",
    "unitygamedeveloper": "Game Development",
    "unrealenginedeveloper": "Game Development",
    "gameplayprogrammer": "Game Development",
    "gamedesigner": "Game Development",
    "gametesterqa": "Game Development",
}


ROLE_ALIASES = {
    "softwaretesterqaengineer": "Software Tester / QA",
    "softwaretester": "Software Tester / QA",
    "qaengineer": "Software Tester / QA",
    "qa": "Software Tester / QA",
    "fullstack": "Full Stack Developer",
    "backend": "Backend Developer",
    "frontend": "Frontend Developer",
    "mobiledeveloper": "Mobile App Developer",
    "mobileapp": "Mobile App Developer",
    "desktopdeveloper": "Desktop Application Developer",
    "mlengineer": "Machine Learning Engineer",
    "machinelearning": "Machine Learning Engineer",
    "deeplearning": "Deep Learning Engineer",
    "bi": "Business Intelligence Analyst",
    "businessintelligence": "Business Intelligence Analyst",
    "soc": "SOC Analyst",
    "pentester": "Penetration Tester",
    "network": "Network Engineer",
    "cloudnetwork": "Cloud Network Engineer",
    "devops": "DevOps Engineer",
    "sre": "Site Reliability Engineer Assistant",
    "ui": "UI Designer",
    "ux": "UX Designer",
    "uiux": "Product Designer",
    "uiuxdesigner": "Product Designer",
    "frontendui": "Frontend UI Developer",
    "projectmanager": "IT Project Coordinator",
    "itprojectmanager": "IT Project Coordinator",
    "database": "Database Administrator",
    "dba": "Database Administrator",
    "datawarehouse": "Data Warehouse Developer",
    "unity": "Unity Game Developer",
    "unreal": "Unreal Engine Developer",
    "gametester": "Game Tester / QA",
    "gametesterqaengineer": "Game Tester / QA",
}


def normalize_career(track: Any, fallback: str = DEFAULT_CAREER) -> str:
    """Return one of the official form Career values for any legacy or role-like label."""
    text = re.sub(r"\s+", " ", str(track or "")).strip()
    if not text:
        return fallback

    key = _key(text)
    if key in CAREER_KEYS:
        return CAREER_KEYS[key]
    if key in CAREER_ALIASES:
        return CAREER_ALIASES[key]
    if key in ROLE_TO_CAREER:
        return ROLE_TO_CAREER[key]

    words = _words(text)
    if ("ui ux" in words or "ui" in words and "ux" in words) and "design" in words:
        return "UI/UX Design"
    if "artificial intelligence" in words or "machine learning" in words or words == "ai":
        return "Artificial Intelligence"
    if "data" in words and "base" not in words:
        return "Data Science"
    if "cyber" in words or "security" in words:
        return "Cybersecurity"
    if "network" in words:
        return "Networks"
    if "cloud" in words or "devops" in words or "site reliability" in words:
        return "Cloud Computing"
    if "database" in words or words == "sql":
        return "Database Administration"
    if "game" in words or "unity" in words or "unreal" in words:
        return "Game Development"
    if "business" in words or "systems analyst" in words or "information system" in words:
        return "Information Systems"
    if "software" in words or "developer" in words or "frontend" in words or "backend" in words or "web" in words:
        return "Software Development"

    return fallback


def is_official_career(track: Any) -> bool:
    """Return True when the provided value is already an official Career key shape."""
    return _key(track) in CAREER_KEYS


def career_roles(career: Any) -> List[str]:
    return list(OFFICIAL_ROLES_BY_CAREER.get(normalize_career(career), []))


def role_parent_career(role: Any) -> str:
    key = _key(role)
    if not key:
        return ""
    official_role = ROLE_KEYS.get(key) or ROLE_ALIASES.get(key)
    return ROLE_TO_CAREER.get(_key(official_role), "")


def normalize_role(role: Any, career: Any | None = None, fallback: str = "") -> str:
    """Return an official Role, constrained to its official parent Career when provided."""
    career_name = normalize_career(career) if career else ""
    allowed = career_roles(career_name) if career_name else []
    text = re.sub(r"\s+", " ", str(role or "")).strip()
    key = _key(text)

    official_role = ROLE_KEYS.get(key) or ROLE_ALIASES.get(key)
    if official_role and (not allowed or official_role in allowed):
        return official_role

    if official_role and allowed:
        return fallback if fallback in allowed else allowed[0]

    if text and allowed:
        for candidate in allowed:
            candidate_key = _key(candidate)
            if key and (key in candidate_key or candidate_key in key):
                return candidate
        return fallback if fallback in allowed else allowed[0]

    if text and not allowed:
        return official_role or text

    if allowed:
        return fallback if fallback in allowed else allowed[0]
    return fallback


def normalize_roles(roles: Iterable[Any], career: Any | None = None) -> List[str]:
    output: List[str] = []
    seen = set()
    if isinstance(roles, str):
        roles = [roles]
    for role in roles or []:
        normalized = normalize_role(role, career)
        key = _key(normalized)
        if normalized and key not in seen:
            output.append(normalized)
            seen.add(key)
    if not output and career:
        default_role = normalize_role("", career)
        if default_role:
            output.append(default_role)
    return output

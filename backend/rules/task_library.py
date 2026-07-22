from __future__ import annotations

import copy
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Sequence
from backend.rules.role_skills import CAREER_CATEGORY_SKILLS, ROLE_SKILLS


PROJECT_ROOT = Path(__file__).resolve().parents[2]
TASKS_ROOT = PROJECT_ROOT / "Tasks"

PHASE_IDS = ["phase_1", "phase_2", "phase_3", "phase_4", "phase_5"]
TASK_TYPES = {"department", "career", "role", "soft_skill"}
PHASE_TASK_ORDER = [
    "department",
    "career",
    "role",
    "role",
    "department",
    "career",
    "role",
    "role",
    "career",
    "role",
    "role",
    "soft_skill",
    "career",
    "role",
    "role",
    "role",
]
EXPECTED_TASK_COUNTS = {
    "department": 2,
    "career": 4,
    "role": 9,
    "soft_skill": 1,
}
EXPECTED_ROADMAP_DISTRIBUTION = {
    "department": 10,
    "career": 20,
    "role": 45,
    "soft_skill": 5,
}
TOTAL_FIXED_TASKS = 80


class FixedTaskLibraryError(ValueError):
    """Raised when the fixed task files cannot satisfy the roadmap contract."""


def load_fixed_task_library() -> Dict[str, Dict[str, Dict[str, List[Dict[str, Any]]]]]:
    return copy.deepcopy(_load_fixed_task_library_cached(str(TASKS_ROOT)))


def build_fixed_roadmap_tasks(
    *,
    department: str,
    career: str,
    role: str,
    soft_skills: Sequence[str] | None = None,
) -> Dict[str, List[Dict[str, Any]]]:
    library = load_fixed_task_library()
    selected = {
        "department": _select_group(library["department"], department, DEPARTMENT_ALIASES, "department"),
        "career": _select_group(library["career"], career, CAREER_ALIASES, "career"),
        "role": _select_group(library["role"], role, ROLE_ALIASES, "role"),
        "soft_skill": _select_soft_skill_group(library["soft_skill"], soft_skills or []),
    }

    phases: Dict[str, List[Dict[str, Any]]] = {}
    for phase_id in PHASE_IDS:
        buckets = {
            task_type: list(selected[task_type].get(phase_id) or [])
            for task_type in TASK_TYPES
        }
        for task_type, expected_count in EXPECTED_TASK_COUNTS.items():
            actual_count = len(buckets[task_type])
            if actual_count < expected_count:
                raise FixedTaskLibraryError(
                    f"Fixed {task_type} task group does not contain {expected_count} tasks for {phase_id}; "
                    f"found {actual_count}. Check {TASKS_ROOT}."
                )

        cursors = {task_type: 0 for task_type in TASK_TYPES}
        phase_tasks: List[Dict[str, Any]] = []
        for task_type in PHASE_TASK_ORDER:
            index = cursors[task_type]
            cursors[task_type] += 1
            phase_tasks.append(copy.deepcopy(buckets[task_type][index]))
        phases[phase_id] = phase_tasks

    _validate_fixed_phase_tasks(phases)
    return phases


@lru_cache(maxsize=1)
def _load_fixed_task_library_cached(root_text: str) -> Dict[str, Dict[str, Dict[str, List[Dict[str, Any]]]]]:
    root = Path(root_text)
    if not root.exists():
        raise FixedTaskLibraryError(f"Fixed task folder not found: {root}")

    library: Dict[str, Dict[str, Dict[str, List[Dict[str, Any]]]]] = {
        "department": {},
        "career": {},
        "role": {},
        "soft_skill": {},
    }

    _merge_groups(library["department"], _read_task_file(root / "Departments tasks.txt"), "department")
    _merge_groups(library["soft_skill"], _read_soft_skill_file(root / "Soft Tasks.txt"), "soft_skill")

    career_dir = root / "Career Tasks"
    if career_dir.exists():
        for path in sorted(career_dir.glob("*.txt")):
            _merge_groups(library["career"], _read_task_file(path), "career")

    roles_dir = root / "Roles Tasks"
    if roles_dir.exists():
        for path in sorted(roles_dir.glob("*/*.txt")):
            _merge_groups(library["role"], _read_task_file(path), "role")

    for task_type, groups in library.items():
        if not groups:
            raise FixedTaskLibraryError(f"No fixed {task_type} tasks were loaded from {root}.")
    return library


def _read_task_file(path: Path) -> Dict[str, Dict[str, List[Dict[str, Any]]]]:
    if not path.exists() or path.stat().st_size == 0:
        return {}

    text = path.read_text(encoding="utf-8-sig")
    try:
        parsed = _parse_js_object_literal(text)
    except json.JSONDecodeError:
        parsed = _parse_relaxed_task_file(text)
    return _coerce_group_mapping(parsed)


def _read_soft_skill_file(path: Path) -> Dict[str, Dict[str, List[Dict[str, Any]]]]:
    parsed = _read_task_file(path)
    if parsed:
        return parsed

    if not path.exists() or path.stat().st_size == 0:
        return {}
    raw = _parse_js_object_literal(path.read_text(encoding="utf-8-sig"))
    if all(phase in raw for phase in PHASE_IDS):
        return {"__default__": {phase: raw.get(phase) or [] for phase in PHASE_IDS}}
    return _coerce_group_mapping(raw)


def _parse_js_object_literal(text: str) -> Any:
    body = re.sub(r"^\s*const\s+\w+\s*=\s*", "", text.strip(), count=1)
    body = re.sub(r";\s*$", "", body.strip())
    body = re.sub(r"([\{,]\s*)([A-Za-z_][A-Za-z0-9_]*)\s*:", r'\1"\2":', body)
    return json.loads(body)


def _parse_relaxed_task_file(text: str) -> Dict[str, Dict[str, List[Dict[str, Any]]]]:
    data: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
    group_name = ""
    phase_id = ""
    task: Dict[str, Any] | None = None
    in_resources = False

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("const "):
            continue

        group_match = re.match(r"(.+?)\s*\{\s*,?$", line)
        if group_match and not line.startswith("{") and "phase_" not in line:
            group_name = _text(group_match.group(1).strip('"'))
            data.setdefault(group_name, {})
            continue

        phase_match = re.match(r"(phase_\d+)\s*:?\s*\[", line)
        if phase_match and group_name:
            phase_id = phase_match.group(1)
            data.setdefault(group_name, {}).setdefault(phase_id, [])
            continue

        if line.startswith("{") and phase_id and not in_resources and task is None:
            task = {"resources": []}
            continue

        if task is None:
            continue

        if line.startswith("resources"):
            in_resources = True
            task.setdefault("resources", [])
            continue

        if in_resources:
            if line.startswith("]"):
                in_resources = False
                continue
            resource = _parse_relaxed_resource(line)
            if resource:
                task.setdefault("resources", []).append(resource)
            continue

        for field in ("title", "type", "skillLamp"):
            if line.startswith(field):
                task[field] = _text(line[len(field) :].rstrip(","))
                break

        if line in {"},", "}"} and task.get("title"):
            data[group_name][phase_id].append(task)
            task = None

    return data


def _parse_relaxed_resource(line: str) -> Dict[str, str]:
    match = re.search(r"title\s+(.+?),\s*url\s+(.+?),\s*type\s+(.+?)\s*\}?,?$", line)
    if not match:
        return {}
    return {
        "title": _text(match.group(1)),
        "url": _normalize_url(_text(match.group(2))),
        "type": _text(match.group(3)),
    }


def _coerce_group_mapping(value: Any) -> Dict[str, Dict[str, List[Dict[str, Any]]]]:
    if not isinstance(value, Mapping):
        return {}
    if all(phase in value for phase in PHASE_IDS):
        return {"__default__": {phase: list(value.get(phase) or []) for phase in PHASE_IDS}}

    groups: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
    for group_name, phases in value.items():
        if not isinstance(phases, Mapping):
            continue
        phase_map = {
            phase_id: list(phases.get(phase_id) or [])
            for phase_id in PHASE_IDS
        }
        if any(phase_map.values()):
            groups[_text(group_name)] = phase_map
    return groups


def _merge_groups(
    target: Dict[str, Dict[str, List[Dict[str, Any]]]],
    source: Dict[str, Dict[str, List[Dict[str, Any]]]],
    task_type: str,
) -> None:
    for group_name, phases in source.items():
        clean_group_name = _text(group_name)
        if not clean_group_name:
            continue
        target.setdefault(clean_group_name, {phase_id: [] for phase_id in PHASE_IDS})
        for phase_id in PHASE_IDS:
            normalized = [
                _normalize_task(task, task_type)
                for task in phases.get(phase_id, [])
                if isinstance(task, Mapping)
            ]
            target[clean_group_name][phase_id].extend(normalized)


def _normalize_task(task: Mapping[str, Any], expected_type: str) -> Dict[str, Any]:
    task_type = _normalize_task_type(task.get("type"), expected_type)
    skill_lamp = _text(task.get("skillLamp"))
    title = _text(task.get("title"))
    normalized = {
        "title": title,
        "type": task_type,
        "skillLamp": skill_lamp,
        "resources": _resources_for_task(
            _normalize_resources(task.get("resources")),
            skill=skill_lamp,
            context=title,
            source_type=task_type,
        ),
    }
    missing = [key for key in ("title", "type", "skillLamp") if not normalized[key]]
    if missing:
        raise FixedTaskLibraryError(f"Fixed task is missing {', '.join(missing)}: {task!r}")
    if task_type != expected_type:
        normalized["type"] = expected_type
    if len(normalized["resources"]) != 3:
        raise FixedTaskLibraryError(f"Fixed task must contain exactly 3 resources: {normalized['title']}")
    return normalized


def _normalize_task_type(value: Any, expected_type: str) -> str:
    text = _key(value)
    aliases = {
        "softskill": "soft_skill",
        "softskills": "soft_skill",
        "soft_skill": "soft_skill",
    }
    if text in aliases:
        return aliases[text]
    if text in TASK_TYPES:
        return text
    return expected_type


def _normalize_resources(value: Any) -> List[Dict[str, str]]:
    resources = []
    for index, resource in enumerate(value if isinstance(value, list) else []):
        if not isinstance(resource, Mapping):
            continue
        url = _normalize_url(_text(resource.get("url") or resource.get("href") or resource.get("link")))
        resources.append(
            {
                "title": _known_resource_title(url)
                or _text(resource.get("title") or resource.get("name") or resource.get("label") or f"Resource {index + 1}"),
                "url": url,
                "type": _text(resource.get("type") or resource.get("kind") or "Resource"),
            }
        )
    return resources[:3]


def _normalize_url(value: str) -> str:
    url = _text(value)
    if not url:
        return ""
    had_scheme = bool(re.match(r"^https?://", url, re.IGNORECASE))
    if url.startswith("https") and not had_scheme:
        url = "https://" + url[5:]
    elif url.startswith("http") and not had_scheme:
        url = "http://" + url[4:]
    if not had_scheme:
        url = re.sub(r"(\.(?:com|org|net|io|edu|gov|co|dev))(?=[A-Za-z0-9])", r"\1/", url, count=1)
    return _URL_REPLACEMENTS.get(_canonical_url_key_raw(url), url)


def _resources_for_task(
    resources: Sequence[Mapping[str, Any]],
    *,
    skill: str,
    context: str,
    source_type: str,
) -> List[Dict[str, str]]:
    selected: List[Dict[str, str]] = []
    seen_urls: set[str] = set()

    def add(resource: Mapping[str, Any]) -> None:
        if len(selected) >= 3:
            return
        url = _normalize_url(_text(resource.get("url")))
        if not url or _is_search_resource(url):
            return
        key = _canonical_url_key(url)
        if key in seen_urls:
            return
        selected.append(
            {
                "title": _known_resource_title(url) or _text(resource.get("title") or "Resource"),
                "url": url,
                "type": _text(resource.get("type") or "Resource"),
            }
        )
        seen_urls.add(key)

    for resource in resources:
        add(resource)
    for resource in _curated_resources_for_skill(skill, context=context, source_type=source_type):
        add(resource)
    for resource in _GENERAL_DIRECT_RESOURCES:
        add(resource)
    return selected[:3]


def _is_search_resource(url: str) -> bool:
    text = url.casefold()
    return any(
        marker in text
        for marker in (
            "coursera.org/search",
            "freecodecamp.org/news/search",
            "github.com/search",
            "/search?",
            "?query=",
            "&query=",
        )
    )


def _canonical_url_key(url: str) -> str:
    return _canonical_url_key_raw(_normalize_url(url))


def _canonical_url_key_raw(url: str) -> str:
    return re.sub(r"[?#].*$", "", str(url or "").rstrip("/")).casefold()


_URL_REPLACEMENTS = {
    "https://astqb.org/stqb-istqb-principles-of-software-testing": "https://www.istqb.org/certifications/certified-tester-foundation-level",
    "https://csrc.nist.gov/publications/sp800": "https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final",
    "https://en.cppreference.com/w/cpp": "https://cplusplus.com/doc/tutorial/",
    "https://docs.splunk.com/documentation/splunk/latest/searchtutorial/welcometothesearchtutorial": "https://learn.microsoft.com/en-us/azure/azure-monitor/logs/get-started-queries",
    "https://help.figma.com/hc/en-us/articles/360039818874-create-advanced-animations-with-smart-animate": "https://help.figma.com/hc/en-us/articles/360039818874-Smart-animate-layers-between-frames",
    "https://help.figma.com/hc/en-us/articles/360040450513-create-layout-grids-with-grids-columns-and-rows": "https://help.figma.com/hc/en-us/articles/360040450513-Create-layout-guides",
    "https://www.gnu.org/software/bash/manual/bash.html": "https://www.freecodecamp.org/news/shell-scripting-crash-course-how-to-write-bash-scripts-in-linux/",
    "https://learn.unity.com/tutorial/level-design": "https://unity.com/how-to/level-design-tips",
    "https://linuxjourney.com": "https://www.redhat.com/en/topics/linux/what-is-linux",
    "https://reactnative.dev/docs/getting-started": "https://docs.expo.dev/tutorial/create-your-first-app/",
    "https://support.google.com/calendar/answer/2465776": "https://todoist.com/productivity-methods/time-blocking",
    "https://www.atlassian.com/work-management/project-management/requirements-gathering": "https://www.ibm.com/think/topics/what-is-requirements-management",
    "https://www.canva.com/learn/portfolio": "https://www.freecodecamp.org/news/how-to-build-a-developer-portfolio-website/",
    "https://www.cisco.com/c/en/us/solutions/small-business/resource-center/networking/networking-basics.html": "https://www.ibm.com/think/topics/networking",
    "https://www.cisa.gov/resources-tools/resources/incident-response-plan-irap": "https://www.cisa.gov/resources-tools/resources/federal-government-cybersecurity-incident-and-vulnerability-response-playbooks",
    "https://www.cisa.gov/secure-our-world/cybersecurity-basics": "https://www.cisa.gov/secure-our-world",
    "https://www.cloudflare.com/learning/dns/glossary/what-is-my-ip-address": "https://www.geeksforgeeks.org/computer-science-fundamentals/what-is-an-ip-address/",
    "https://www.cloudflare.com/learning/network-layer/network-security": "https://www.fortinet.com/resources/cyberglossary/network-security",
    "https://www.cloudflare.com/learning/network-layer/what-is-a-computer-network": "https://www.geeksforgeeks.org/computer-networks/basics-computer-networking/",
    "https://www.cloudflare.com/learning/network-layer/what-is-a-lan": "https://www.techtarget.com/searchnetworking/definition/local-area-network-LAN",
    "https://www.cloudflare.com/learning/network-layer/what-is-a-network-switch": "https://www.techtarget.com/searchnetworking/definition/switch",
    "https://www.cloudflare.com/learning/network-layer/what-is-a-router": "https://www.techtarget.com/searchnetworking/definition/router",
    "https://www.cloudflare.com/learning/network-layer/what-is-a-subnet": "https://www.practicalnetworking.net/series/subnetting/subnetting/",
    "https://www.cloudflare.com/learning/network-layer/what-is-routing": "https://www.practicalnetworking.net/series/packet-traveling/routing/",
    "https://www.cloudflare.com/learning/network-layer/what-is-network-security": "https://www.fortinet.com/resources/cyberglossary/network-security",
    "https://www.cloudflare.com/learning/security/what-is-a-firewall": "https://www.fortinet.com/resources/cyberglossary/firewall",
    "https://www.kaggle.com/docs/notebooks": "https://docs.jupyter.org/en/latest/",
    "https://www.ministryoftesting.com/software-testing-essentials": "https://www.geeksforgeeks.org/software-testing/software-testing-basics/",
    "https://www.statisticshowto.com/probability-and-statistics": "https://www.khanacademy.org/math/statistics-probability",
    "https://www.tableau.com/learn/starter-kits": "https://help.tableau.com/current/guides/get-started-tutorial/en-us/get-started-tutorial-home.htm",
}


def _known_resource_title(url: str) -> str:
    key = _canonical_url_key(url)
    known_titles = {
        "https://pandas.pydata.org/docs/user_guide/missing_data.html": "Pandas Missing Data",
        "https://pandas.pydata.org/docs/getting_started/index.html": "Pandas Getting Started",
        "https://matplotlib.org/stable/tutorials/index.html": "Matplotlib Tutorials",
        "https://scikit-learn.org/stable/supervised_learning.html": "Scikit Learn Supervised Learning",
        "https://scikit-learn.org/stable/modules/model_evaluation.html": "Scikit Learn Model Evaluation",
        "https://scikit-learn.org/stable/modules/preprocessing.html": "Scikit Learn Preprocessing",
        "https://scikit-learn.org/stable/modules/feature_extraction.html": "Scikit Learn Feature Extraction",
        "https://www.python.org/about/gettingstarted": "Python Getting Started",
        "https://help.figma.com/hc/en-us/categories/360002051613-get-started": "Figma Get Started",
        "https://www.cloudflare.com/learning/network-layer/what-is-a-network-switch": "Cloudflare Network Switch",
        "https://www.cloudflare.com/learning/security/what-is-a-firewall": "Cloudflare Firewall Guide",
        "https://help.figma.com/hc/en-us/articles/360040314193-guide-to-prototyping-in-figma": "Figma Prototyping",
        "https://cplusplus.com/doc/tutorial": "C++ Tutorial",
        "https://docs.expo.dev/tutorial/create-your-first-app": "Expo React Native Tutorial",
        "https://help.figma.com/hc/en-us/articles/360039818874-smart-animate-layers-between-frames": "Figma Smart Animate",
        "https://help.figma.com/hc/en-us/articles/360040450513-create-layout-guides": "Figma Layout Guides",
        "https://learn.microsoft.com/en-us/azure/azure-monitor/logs/get-started-queries": "Microsoft Log Query Tutorial",
        "https://help.tableau.com/current/guides/get-started-tutorial/en-us/get-started-tutorial-home.htm": "Tableau Get Started Tutorial",
        "https://unity.com/how-to/level-design-tips": "Unity Level Design Tips",
        "https://www.cisa.gov/secure-our-world": "CISA Secure Our World",
        "https://www.cisa.gov/resources-tools/resources/federal-government-cybersecurity-incident-and-vulnerability-response-playbooks": "CISA Incident Response Playbooks",
        "https://www.fortinet.com/resources/cyberglossary/firewall": "Fortinet Firewall Guide",
        "https://www.fortinet.com/resources/cyberglossary/network-security": "Fortinet Network Security",
        "https://www.freecodecamp.org/news/shell-scripting-crash-course-how-to-write-bash-scripts-in-linux": "freeCodeCamp Bash Scripting",
        "https://www.freecodecamp.org/news/how-to-build-a-developer-portfolio-website": "freeCodeCamp Developer Portfolio",
        "https://www.geeksforgeeks.org/computer-networks/basics-computer-networking": "GeeksforGeeks Networking Basics",
        "https://www.geeksforgeeks.org/computer-science-fundamentals/what-is-an-ip-address": "GeeksforGeeks IP Address",
        "https://www.geeksforgeeks.org/software-testing/software-testing-basics": "GeeksforGeeks Software Testing Basics",
        "https://www.ibm.com/think/topics/what-is-requirements-management": "IBM Requirements Management",
        "https://www.istqb.org/certifications/certified-tester-foundation-level": "ISTQB Foundation Level",
        "https://www.khanacademy.org/math/statistics-probability": "Khan Academy Statistics and Probability",
        "https://www.practicalnetworking.net/series/packet-traveling/routing": "Practical Networking Routing",
        "https://www.redhat.com/en/topics/linux/what-is-linux": "Red Hat What Is Linux",
        "https://www.techtarget.com/searchnetworking/definition/local-area-network-lan": "TechTarget LAN Definition",
        "https://www.techtarget.com/searchnetworking/definition/router": "TechTarget Router Definition",
        "https://www.techtarget.com/searchnetworking/definition/switch": "TechTarget Network Switch",
        "https://todoist.com/productivity-methods/time-blocking": "Todoist Time Blocking",
    }
    return known_titles.get(key, "")


def _res(title: str, url: str, resource_type: str = "Guide") -> Dict[str, str]:
    return {"title": title, "url": url, "type": resource_type}


_GENERAL_DIRECT_RESOURCES = [
    _res("GitHub Hello World", "https://docs.github.com/en/get-started/start-your-journey/hello-world", "Documentation"),
    _res("GitHub About READMEs", "https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes", "Documentation"),
    _res("Markdown Basic Syntax", "https://www.markdownguide.org/basic-syntax/", "Reference"),
]

_PYTHON_RESOURCES = [
    _res("Python Official Tutorial", "https://docs.python.org/3/tutorial/", "Documentation"),
    _res("Python Getting Started", "https://www.python.org/about/gettingstarted/", "Guide"),
    _res("Programiz Python Basics", "https://www.programiz.com/python-programming", "Guide"),
]

_JAVASCRIPT_RESOURCES = [
    _res("MDN JavaScript Guide", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide", "Documentation"),
    _res("JavaScript Info Fundamentals", "https://javascript.info/first-steps", "Guide"),
    _res("Node.js Learn", "https://nodejs.org/en/learn", "Documentation"),
]

_WEB_FRONTEND_RESOURCES = [
    _res("MDN HTML Basics", "https://developer.mozilla.org/en-US/docs/Learn/HTML/Introduction_to_HTML", "Guide"),
    _res("MDN CSS Basics", "https://developer.mozilla.org/en-US/docs/Learn/CSS/First_steps", "Guide"),
    _res("MDN Responsive Design", "https://developer.mozilla.org/en-US/docs/Learn/CSS/CSS_layout/Responsive_Design", "Guide"),
]

_REACT_RESOURCES = [
    _res("React Learn", "https://react.dev/learn", "Documentation"),
    _res("React Thinking in React", "https://react.dev/learn/thinking-in-react", "Guide"),
    _res("Vite React Guide", "https://vite.dev/guide/", "Documentation"),
]

_ACCESSIBILITY_RESOURCES = [
    _res("W3C Accessibility Fundamentals", "https://www.w3.org/WAI/fundamentals/accessibility-intro/", "Guide"),
    _res("WCAG Quick Reference", "https://www.w3.org/WAI/WCAG22/quickref/", "Reference"),
    _res("MDN Accessibility", "https://developer.mozilla.org/en-US/docs/Learn/Accessibility", "Guide"),
]

_API_RESOURCES = [
    _res("MDN HTTP Overview", "https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview", "Guide"),
    _res("Postman API Basics", "https://learning.postman.com/docs/introduction/overview/", "Documentation"),
    _res("REST API Tutorial", "https://restfulapi.net/", "Guide"),
]

_API_SECURITY_RESOURCES = [
    _res("OWASP API Security Top 10", "https://owasp.org/API-Security/editions/2023/en/0x00-header/", "Guide"),
    _res("OWASP Authentication Cheat Sheet", "https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html", "Guide"),
    _res("OWASP Authorization Cheat Sheet", "https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html", "Guide"),
]

_DATABASE_RESOURCES = [
    _res("PostgreSQL Tutorial", "https://www.postgresql.org/docs/current/tutorial.html", "Documentation"),
    _res("IBM Database Basics", "https://www.ibm.com/topics/database", "Guide"),
    _res("Lucidchart ERD Guide", "https://www.lucidchart.com/pages/er-diagrams", "Guide"),
]

_BACKUP_RESOURCES = [
    _res("PostgreSQL Backup and Restore", "https://www.postgresql.org/docs/current/backup.html", "Documentation"),
    _res("MongoDB Backup Methods", "https://www.mongodb.com/docs/manual/core/backups/", "Documentation"),
    _res("AWS Backup Documentation", "https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html", "Documentation"),
]

_SQL_RESOURCES = [
    _res("SQLBolt Lessons", "https://sqlbolt.com/", "Tutorial"),
    _res("PostgreSQL Tutorial", "https://www.postgresql.org/docs/current/tutorial.html", "Documentation"),
    _res("Mode SQL Tutorial", "https://mode.com/sql-tutorial/", "Tutorial"),
]

_SQL_PERFORMANCE_RESOURCES = [
    _res("PostgreSQL EXPLAIN", "https://www.postgresql.org/docs/current/using-explain.html", "Documentation"),
    _res("PostgreSQL Indexes", "https://www.postgresql.org/docs/current/indexes.html", "Documentation"),
    _res("Use The Index Luke", "https://use-the-index-luke.com/", "Guide"),
]

_DATA_CLEANING_RESOURCES = [
    _res("Pandas Missing Data", "https://pandas.pydata.org/docs/user_guide/missing_data.html", "Documentation"),
    _res("Pandas Duplicate Labels", "https://pandas.pydata.org/docs/user_guide/duplicates.html", "Documentation"),
    _res("IBM Data Cleaning", "https://www.ibm.com/think/topics/data-cleaning", "Guide"),
]

_DATA_ANALYSIS_RESOURCES = [
    _res("Pandas Getting Started", "https://pandas.pydata.org/docs/getting_started/index.html", "Documentation"),
    _res("Pandas User Guide", "https://pandas.pydata.org/docs/user_guide/index.html", "Documentation"),
    _res("Google Data Analytics", "https://grow.google/certificates/data-analytics/", "Course"),
]

_DATA_VISUALIZATION_RESOURCES = [
    _res("Matplotlib Tutorials", "https://matplotlib.org/stable/tutorials/index.html", "Documentation"),
    _res("Seaborn Tutorial", "https://seaborn.pydata.org/tutorial.html", "Documentation"),
    _res("Data Visualization Catalogue", "https://datavizcatalogue.com/", "Reference"),
]

_BI_RESOURCES = [
    _res("Microsoft Power BI Learning", "https://learn.microsoft.com/en-us/power-bi/fundamentals/", "Documentation"),
    _res("Tableau Get Started Tutorial", "https://help.tableau.com/current/guides/get-started-tutorial/en-us/get-started-tutorial-home.htm", "Guide"),
    _res("Microsoft Dashboard Design", "https://learn.microsoft.com/en-us/power-bi/create-reports/service-dashboards", "Documentation"),
]

_JUPYTER_RESOURCES = [
    _res("Jupyter Documentation", "https://docs.jupyter.org/en/latest/", "Documentation"),
    _res("Google Colab Intro", "https://colab.research.google.com/notebooks/intro.ipynb", "Tool"),
    _res("JupyterLab Documentation", "https://jupyterlab.readthedocs.io/en/stable/", "Documentation"),
]

_MACHINE_LEARNING_RESOURCES = [
    _res("Google Machine Learning Crash Course", "https://developers.google.com/machine-learning/crash-course", "Course"),
    _res("Scikit Learn Getting Started", "https://scikit-learn.org/stable/getting_started.html", "Documentation"),
    _res("Scikit Learn Supervised Learning", "https://scikit-learn.org/stable/supervised_learning.html", "Documentation"),
]

_AI_FUNDAMENTALS_RESOURCES = [
    _res("Elements of AI", "https://www.elementsofai.com/", "Course"),
    _res("IBM Artificial Intelligence", "https://www.ibm.com/topics/artificial-intelligence", "Guide"),
    _res("Google Machine Learning Crash Course", "https://developers.google.com/machine-learning/crash-course", "Course"),
]

_ML_EVALUATION_RESOURCES = [
    _res("Scikit Learn Model Evaluation", "https://scikit-learn.org/stable/modules/model_evaluation.html", "Documentation"),
    _res("Google Classification Metrics", "https://developers.google.com/machine-learning/crash-course/classification/accuracy-precision-recall", "Course"),
    _res("Scikit Learn Cross Validation", "https://scikit-learn.org/stable/modules/cross_validation.html", "Documentation"),
]

_ML_PREPROCESSING_RESOURCES = [
    _res("Scikit Learn Preprocessing", "https://scikit-learn.org/stable/modules/preprocessing.html", "Documentation"),
    _res("Scikit Learn Feature Extraction", "https://scikit-learn.org/stable/modules/feature_extraction.html", "Documentation"),
    _res("Pandas Missing Data", "https://pandas.pydata.org/docs/user_guide/missing_data.html", "Documentation"),
]

_DEEP_LEARNING_RESOURCES = [
    _res("TensorFlow Keras Guide", "https://www.tensorflow.org/guide/keras", "Documentation"),
    _res("PyTorch Build Model Tutorial", "https://pytorch.org/tutorials/beginner/basics/buildmodel_tutorial.html", "Tutorial"),
    _res("Google Neural Networks", "https://developers.google.com/machine-learning/crash-course/neural-networks", "Course"),
]

_NLP_RESOURCES = [
    _res("Hugging Face NLP Course", "https://huggingface.co/learn/nlp-course/chapter1/1", "Course"),
    _res("NLTK Book", "https://www.nltk.org/book/", "Book"),
    _res("spaCy Usage", "https://spacy.io/usage", "Documentation"),
]

_COMPUTER_VISION_RESOURCES = [
    _res("OpenCV Python Tutorials", "https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html", "Documentation"),
    _res("TensorFlow Image Classification", "https://www.tensorflow.org/tutorials/images/classification", "Tutorial"),
    _res("PyTorch Transfer Learning", "https://pytorch.org/tutorials/beginner/transfer_learning_tutorial.html", "Tutorial"),
]

_CYBERSECURITY_RESOURCES = [
    _res("CISA Cybersecurity Basics", "https://www.cisa.gov/secure-our-world/cybersecurity-basics", "Guide"),
    _res("NIST Cybersecurity Framework", "https://www.nist.gov/cyberframework", "Guide"),
    _res("OWASP Top 10", "https://owasp.org/www-project-top-ten/", "Guide"),
]

_INCIDENT_RESPONSE_RESOURCES = [
    _res("NIST Incident Handling Guide", "https://csrc.nist.gov/publications/detail/sp/800-61/rev-2/final", "Guide"),
    _res("CISA Incident Response", "https://www.cisa.gov/resources-tools/resources/incident-response-plan-irap", "Guide"),
    _res("MITRE ATT&CK", "https://attack.mitre.org/", "Reference"),
]

_FORENSICS_RESOURCES = [
    _res("NIST Forensics Guide", "https://csrc.nist.gov/publications/detail/sp/800-86/final", "Guide"),
    _res("Autopsy User Documentation", "https://sleuthkit.org/autopsy/docs/user-docs/", "Documentation"),
    _res("SANS DFIR Posters", "https://www.sans.org/posters/?focus-area=digital-forensics", "Reference"),
]

_NETWORKING_RESOURCES = [
    _res("GeeksforGeeks Networking Basics", "https://www.geeksforgeeks.org/computer-networks/basics-computer-networking/", "Guide"),
    _res("IBM Networking", "https://www.ibm.com/think/topics/networking", "Guide"),
    _res("Practical Networking Subnetting", "https://www.practicalnetworking.net/series/subnetting/subnetting/", "Tutorial"),
]

_NETWORK_SECURITY_RESOURCES = [
    _res("Fortinet Network Security", "https://www.fortinet.com/resources/cyberglossary/network-security", "Guide"),
    _res("Fortinet Firewall Guide", "https://www.fortinet.com/resources/cyberglossary/firewall", "Guide"),
    _res("CISA Zero Trust Maturity Model", "https://www.cisa.gov/resources-tools/resources/zero-trust-maturity-model", "Guide"),
]

_CLOUD_RESOURCES = [
    _res("AWS Cloud Concepts", "https://docs.aws.amazon.com/whitepapers/latest/aws-overview/introduction.html", "Documentation"),
    _res("Azure Cloud Concepts", "https://learn.microsoft.com/en-us/training/modules/describe-cloud-compute/", "Course"),
    _res("Google Cloud Architecture Framework", "https://cloud.google.com/architecture/framework", "Documentation"),
]

_CLOUD_SECURITY_RESOURCES = [
    _res("AWS Security Best Practices", "https://docs.aws.amazon.com/whitepapers/latest/aws-security-best-practices/welcome.html", "Documentation"),
    _res("Azure Security Fundamentals", "https://learn.microsoft.com/en-us/azure/security/fundamentals/overview", "Documentation"),
    _res("CSA Cloud Controls Matrix", "https://cloudsecurityalliance.org/research/cloud-controls-matrix", "Guide"),
]

_DEVOPS_RESOURCES = [
    _res("Docker Get Started", "https://docs.docker.com/get-started/", "Documentation"),
    _res("GitHub Actions Quickstart", "https://docs.github.com/en/actions/writing-workflows/quickstart", "Documentation"),
    _res("Google SRE Book", "https://sre.google/sre-book/table-of-contents/", "Book"),
]

_LINUX_RESOURCES = [
    _res("Red Hat What Is Linux", "https://www.redhat.com/en/topics/linux/what-is-linux", "Guide"),
    _res("Ubuntu Command Line", "https://ubuntu.com/tutorials/command-line-for-beginners", "Tutorial"),
    _res("freeCodeCamp Bash Scripting", "https://www.freecodecamp.org/news/shell-scripting-crash-course-how-to-write-bash-scripts-in-linux/", "Guide"),
]

_UI_DESIGN_RESOURCES = [
    _res("Material Design Foundations", "https://m3.material.io/foundations", "Guide"),
    _res("Figma Design Basics", "https://www.figma.com/resource-library/design-basics/", "Guide"),
    _res("Nielsen Norman Visual Hierarchy", "https://www.nngroup.com/articles/visual-hierarchy-ux-definition/", "Guide"),
]

_UX_RESOURCES = [
    _res("Nielsen Norman UX Definition", "https://www.nngroup.com/articles/definition-user-experience/", "Guide"),
    _res("Nielsen Norman UX Research Methods", "https://www.nngroup.com/articles/which-ux-research-methods/", "Guide"),
    _res("Usability.gov User Research", "https://www.usability.gov/what-and-why/user-research.html", "Guide"),
]

_FIGMA_RESOURCES = [
    _res("Figma Get Started", "https://help.figma.com/hc/en-us/categories/360002051613-Get-started", "Documentation"),
    _res("Figma Design Basics", "https://www.figma.com/resource-library/design-basics/", "Guide"),
    _res("Figma Prototyping", "https://help.figma.com/hc/en-us/articles/360040314193-Guide-to-prototyping-in-Figma", "Documentation"),
]

_PROJECT_MANAGEMENT_RESOURCES = [
    _res("Atlassian Project Management", "https://www.atlassian.com/project-management", "Guide"),
    _res("Scrum Guide", "https://scrumguides.org/scrum-guide.html", "Guide"),
    _res("Kanban Guide", "https://kanbanguides.org/english/", "Guide"),
]

_TESTING_RESOURCES = [
    _res("ISTQB Foundation Level", "https://www.istqb.org/certifications/certified-tester-foundation-level", "Guide"),
    _res("Atlassian Bug Tracking", "https://www.atlassian.com/agile/software-development/bug-tracking", "Guide"),
    _res("GeeksforGeeks Software Testing Basics", "https://www.geeksforgeeks.org/software-testing/software-testing-basics/", "Guide"),
]

_BUSINESS_ANALYSIS_RESOURCES = [
    _res("Atlassian Requirements Gathering", "https://www.atlassian.com/work-management/project-management/requirements-gathering", "Guide"),
    _res("Lucidchart Process Mapping", "https://www.lucidchart.com/pages/process-mapping", "Guide"),
    _res("IBM Business Process Management", "https://www.ibm.com/topics/business-process-management", "Guide"),
]

_SYSTEMS_ANALYSIS_RESOURCES = [
    _res("Lucidchart UML Diagram Guide", "https://www.lucidchart.com/pages/uml-diagram", "Guide"),
    _res("Lucidchart Use Case Diagram Guide", "https://www.lucidchart.com/pages/uml-use-case-diagram", "Guide"),
    _res("Lucidchart Workflow Diagram Guide", "https://www.lucidchart.com/pages/workflow-diagram", "Guide"),
]

_SOFT_SKILL_RESOURCES = [
    _res("Harvard Public Speaking Tips", "https://professional.dce.harvard.edu/blog/10-tips-for-improving-your-public-speaking-skills/", "Guide"),
    _res("Atlassian Team Communication", "https://www.atlassian.com/blog/teamwork/team-communication", "Guide"),
    _res("MindTools Time Management", "https://www.mindtools.com/arb6j5a/what-is-time-management", "Guide"),
]

_TECHNICAL_WRITING_RESOURCES = [
    _res("Google Technical Writing", "https://developers.google.com/tech-writing", "Course"),
    _res("Write the Docs Beginners Guide", "https://www.writethedocs.org/guide/writing/beginners-guide-to-docs/", "Guide"),
    _res("GitHub About READMEs", "https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes", "Documentation"),
]

_GAME_RESOURCES = [
    _res("Unity Learn", "https://learn.unity.com/", "Course"),
    _res("Unity Manual", "https://docs.unity3d.com/Manual/index.html", "Documentation"),
    _res("Unreal Engine Documentation", "https://dev.epicgames.com/documentation/en-us/unreal-engine/", "Documentation"),
]

_GAME_DESIGN_RESOURCES = [
    _res("Game Design Concepts", "https://gamedesignconcepts.wordpress.com/", "Course"),
    _res("Unity Level Design Tips", "https://unity.com/how-to/level-design-tips", "Guide"),
    _res("Unreal Level Blockout", "https://dev.epicgames.com/documentation/en-us/unreal-engine/designer-01-project-setup-and-level-blockout-in-unreal-engine", "Documentation"),
]

_C_SHARP_RESOURCES = [
    _res("Microsoft C# Tour", "https://learn.microsoft.com/en-us/dotnet/csharp/tour-of-csharp/", "Documentation"),
    _res("Microsoft C# Fundamentals", "https://learn.microsoft.com/en-us/training/paths/get-started-c-sharp-part-1/", "Course"),
    _res("Unity C# Scripting", "https://docs.unity3d.com/Manual/ScriptingSection.html", "Documentation"),
]

_C_PLUS_PLUS_RESOURCES = [
    _res("Microsoft C++ Language Reference", "https://learn.microsoft.com/en-us/cpp/cpp/cpp-language-reference", "Documentation"),
    _res("C++ Tutorial", "https://cplusplus.com/doc/tutorial/", "Tutorial"),
    _res("Unreal C++ Programming", "https://dev.epicgames.com/documentation/en-us/unreal-engine/programming-with-cplusplus-in-unreal-engine", "Documentation"),
]

_JAVA_RESOURCES = [
    _res("Java Tutorials", "https://dev.java/learn/", "Documentation"),
    _res("Oracle Java Tutorial", "https://docs.oracle.com/javase/tutorial/", "Tutorial"),
    _res("JavaFX Documentation", "https://openjfx.io/openjfx-docs/", "Documentation"),
]

_MOBILE_RESOURCES = [
    _res("Flutter Get Started", "https://docs.flutter.dev/get-started/install", "Documentation"),
    _res("Expo React Native Tutorial", "https://docs.expo.dev/tutorial/create-your-first-app/", "Tutorial"),
    _res("Firebase Fundamentals", "https://firebase.google.com/docs/guides", "Documentation"),
]

_EXACT_SKILL_RESOURCES = {
    "python": _PYTHON_RESOURCES,
    "pythonbasics": _PYTHON_RESOURCES,
    "javascript": _JAVASCRIPT_RESOURCES,
    "javascriptbasics": _JAVASCRIPT_RESOURCES,
    "javascriptbackend": [_res("Node.js Learn", "https://nodejs.org/en/learn", "Documentation"), *_API_RESOURCES[:2]],
    "html": _WEB_FRONTEND_RESOURCES,
    "css": _WEB_FRONTEND_RESOURCES,
    "react": _REACT_RESOURCES,
    "reactnative": _MOBILE_RESOURCES,
    "flutter": _MOBILE_RESOURCES,
    "dart": [_res("Dart Language Tour", "https://dart.dev/language", "Documentation"), *_MOBILE_RESOURCES[:2]],
    "firebasebasics": _MOBILE_RESOURCES,
    "c#": _C_SHARP_RESOURCES,
    "c#forgames": _C_SHARP_RESOURCES,
    "c++": _C_PLUS_PLUS_RESOURCES,
    "java": _JAVA_RESOURCES,
    "sql": _SQL_RESOURCES,
    "sqlbasics": _SQL_RESOURCES,
    "joins": [_res("SQLBolt Joins", "https://sqlbolt.com/lesson/select_queries_with_joins", "Tutorial"), *_SQL_RESOURCES[1:]],
    "subqueries": [_res("PostgreSQL Subqueries", "https://www.postgresql.org/docs/current/functions-subquery.html", "Documentation"), *_SQL_RESOURCES[:2]],
    "storedprocedures": [_res("PostgreSQL CREATE PROCEDURE", "https://www.postgresql.org/docs/current/sql-createprocedure.html", "Documentation"), *_SQL_RESOURCES[:2]],
    "views": [_res("PostgreSQL Views", "https://www.postgresql.org/docs/current/tutorial-views.html", "Documentation"), *_SQL_RESOURCES[:2]],
    "figma": _FIGMA_RESOURCES,
    "aifundamentals": _AI_FUNDAMENTALS_RESOURCES,
    "jupyternotebook": _JUPYTER_RESOURCES,
    "unity": _GAME_RESOURCES,
    "unitybasics": _GAME_RESOURCES,
    "unrealengine": _GAME_RESOURCES,
    "unrealenginebasics": _GAME_RESOURCES,
    "blueprints": [_res("Unreal Blueprints", "https://dev.epicgames.com/documentation/en-us/unreal-engine/blueprints-visual-scripting-in-unreal-engine", "Documentation"), *_GAME_RESOURCES[1:]],
    "docker": _DEVOPS_RESOURCES,
    "cicdbasics": _DEVOPS_RESOURCES,
    "linux": _LINUX_RESOURCES,
    "linuxbasics": _LINUX_RESOURCES,
    "powerbi": _BI_RESOURCES,
    "tableau": _BI_RESOURCES,
    "excel": [_res("Microsoft Excel Training", "https://support.microsoft.com/en-us/excel", "Documentation"), *_BI_RESOURCES[:2]],
    "gitgithub": _GENERAL_DIRECT_RESOURCES,
    "gitgithubbasics": _GENERAL_DIRECT_RESOURCES,
    "backupandrestore": _BACKUP_RESOURCES,
    "backupconfiguration": _BACKUP_RESOURCES,
    "bugreporting": _TESTING_RESOURCES,
    "testcases": _TESTING_RESOURCES,
    "testingbasics": _TESTING_RESOURCES,
    "regressiontesting": _TESTING_RESOURCES,
    "performancetestingbasics": _TESTING_RESOURCES,
    "platformtestingbasics": _TESTING_RESOURCES,
    "issuetracking": _PROJECT_MANAGEMENT_RESOURCES,
    "legalLabpractice": _CYBERSECURITY_RESOURCES,
    "legallabpractice": _CYBERSECURITY_RESOURCES,
    "productthinking": _UX_RESOURCES,
    "researchreporting": _TECHNICAL_WRITING_RESOURCES,
    "secureconfiguration": _CYBERSECURITY_RESOURCES,
    "securityreporting": _INCIDENT_RESPONSE_RESOURCES,
    "solutioncomparison": _BUSINESS_ANALYSIS_RESOURCES,
    "switchconfiguration": _NETWORKING_RESOURCES,
    "troubleshooting": _NETWORKING_RESOURCES,
    "wifibasics": _NETWORKING_RESOURCES,
    "systemsanalysisbasics": _SYSTEMS_ANALYSIS_RESOURCES,
    "umlbasics": _SYSTEMS_ANALYSIS_RESOURCES,
    "useraccessmanagement": _API_SECURITY_RESOURCES,
    "usersupport": _PROJECT_MANAGEMENT_RESOURCES,
    "webvulnerabilities": _CYBERSECURITY_RESOURCES,
}

_RESOURCE_RULES = [
    (("api security", "authentication", "authorization", "jwt", "access control"), _API_SECURITY_RESOURCES),
    (("rest api", "api integration", "apis for data", "backend api", "endpoint", "postman"), _API_RESOURCES),
    (("query optimization", "execution plan", "indexing", "performance report", "slow query", "sql performance", "database tuning"), _SQL_PERFORMANCE_RESOURCES),
    (("database security", "user roles", "user permissions", "audit logs", "encryption", "backup protection", "data integrity"), _DATABASE_RESOURCES[:1] + _API_SECURITY_RESOURCES[:2]),
    (("backup", "restore"), _BACKUP_RESOURCES),
    (("database", "data warehouse", "data warehousing", "data pipeline", "etl", "star schema", "fact and dimension", "data modeling", "warehouse"), _DATABASE_RESOURCES),
    (("data cleaning", "data entry", "data preprocessing", "missing", "duplicated"), _DATA_CLEANING_RESOURCES),
    (("data visualization", "dashboard", "chart", "reporting data", "dashboard design", "kpi", "business reporting", "data storytelling", "ml reporting"), _DATA_VISUALIZATION_RESOURCES),
    (("data analysis", "statistics", "business interpretation", "data volume", "survey design"), _DATA_ANALYSIS_RESOURCES),
    (("power bi", "tableau", "business intelligence", "dashboard for ml", "bi integration"), _BI_RESOURCES),
    (("model evaluation", "experiment", "reproducible", "research paper", "literature review"), _ML_EVALUATION_RESOURCES),
    (("ai fundamentals", "artificial intelligence"), _AI_FUNDAMENTALS_RESOURCES),
    (("machine learning", "supervised", "unsupervised", "scikit", "feature engineering", "ml pipeline", "model training", "model deployment", "model optimization"), _MACHINE_LEARNING_RESOURCES),
    (("neural network", "deep learning", "tensorflow", "pytorch", "gpu", "cnn", "rnn"), _DEEP_LEARNING_RESOURCES),
    (("nlp", "text", "tokenization", "sentiment", "transformer", "chatbot", "language model"), _NLP_RESOURCES),
    (("computer vision", "opencv", "image", "object detection", "vision model", "data annotation"), _COMPUTER_VISION_RESOURCES),
    (("cyber", "security awareness", "common cyber", "risk assessment", "security tools", "vulnerability", "reconnaissance", "burp", "owasp", "ethical hacking", "pentest"), _CYBERSECURITY_RESOURCES),
    (("incident", "siem", "soc", "threat", "alert", "log analysis"), _INCIDENT_RESPONSE_RESOURCES),
    (("forensic", "evidence", "chain of custody", "disk analysis", "memory analysis", "file system"), _FORENSICS_RESOURCES),
    (("network security", "firewall", "vpn", "ids", "ips", "secure network", "network monitoring", "threat detection"), _NETWORK_SECURITY_RESOURCES),
    (("network", "ip addressing", "subnet", "routing", "switching", "vlan", "packet tracer", "router", "wi-fi", "device configuration"), _NETWORKING_RESOURCES),
    (("cloud security", "identity and access", "secure cloud", "security groups", "compliance"), _CLOUD_SECURITY_RESOURCES),
    (("cloud", "virtual network", "load balancing", "hybrid networking", "scalability", "cost optimization", "architecture diagram", "solution design"), _CLOUD_RESOURCES),
    (("devops", "ci/cd", "ci cd", "deployment", "automation", "monitoring", "logging", "sre", "uptime", "infrastructure", "scripting", "workflow automation"), _DEVOPS_RESOURCES),
    (("html", "css", "responsive", "frontend", "ui implementation", "ui component", "css framework", "figma to code"), _WEB_FRONTEND_RESOURCES),
    (("accessibility", "wcag"), _ACCESSIBILITY_RESOURCES),
    (("react",), _REACT_RESOURCES),
    (("ui design", "visual hierarchy", "typography", "color theory", "layout design", "design system", "design components", "product design"), _UI_DESIGN_RESOURCES),
    (("ux", "user research", "persona", "user flow", "wireframing", "prototyping", "usability", "information architecture", "interview technique", "user needs"), _UX_RESOURCES),
    (("figma",), _FIGMA_RESOURCES),
    (("system analysis", "systems analysis", "uml", "use case diagram", "workflow modeling"), _SYSTEMS_ANALYSIS_RESOURCES),
    (("business analysis", "requirement", "process", "use case", "workflow", "stakeholder", "erp", "inventory", "finance", "hr workflow", "recommendation report", "client communication", "consulting", "solution comparison"), _BUSINESS_ANALYSIS_RESOURCES),
    (("project management", "agile", "task tracking", "risk tracking", "meeting notes", "progress reporting", "it project", "team communication", "issue tracking", "user support"), _PROJECT_MANAGEMENT_RESOURCES),
    (("testing", "test case", "bug", "regression", "platform testing", "performance testing"), _TESTING_RESOURCES),
    (("documentation", "technical writing", "academic writing", "report writing", "case study", "portfolio", "presentation", "interview", "communication", "leadership", "teamwork", "time management", "adaptability", "critical thinking", "analytical thinking", "problem solving"), _TECHNICAL_WRITING_RESOURCES),
    (("game design", "game mechanics", "level design", "game balance", "player experience", "story and world", "playtesting", "game portfolio"), _GAME_DESIGN_RESOURCES),
    (("unity", "unreal", "game", "gameplay", "collision", "physics", "animation", "lighting", "materials", "player movement", "player controls", "scoring", "game state", "game publishing", "game testing"), _GAME_RESOURCES),
    (("mobile", "app navigation", "local storage", "app deployment", "state management"), _MOBILE_RESOURCES),
    (("oop", "object oriented", "programming fundamentals", "debugging", "error handling", "file handling", "application architecture", "desktop ui", "desktop app packaging"), _PYTHON_RESOURCES),
]


def _curated_resources_for_skill(skill: str, *, context: str, source_type: str) -> List[Dict[str, str]]:
    skill_key = _key(skill)
    exact = _EXACT_SKILL_RESOURCES.get(skill_key)
    if exact:
        return exact

    lookup = re.sub(r"[/_\-]+", " ", f"{skill} {context} {source_type}").casefold()
    for keywords, resources in _RESOURCE_RULES:
        if any(keyword in lookup for keyword in keywords):
            return resources
    return _GENERAL_DIRECT_RESOURCES


def _select_group(
    groups: Mapping[str, Dict[str, List[Dict[str, Any]]]],
    requested: str,
    aliases: Mapping[str, str],
    label: str,
) -> Dict[str, List[Dict[str, Any]]]:
    if not groups:
        raise FixedTaskLibraryError(f"No fixed {label} task groups are available.")

    requested_text = _text(requested)
    requested_key = _key(requested_text)
    alias_name = aliases.get(requested_key)
    candidates = [requested_text, alias_name] if alias_name else [requested_text]

    for candidate in candidates:
        candidate_key = _key(candidate)
        for group_name, phases in groups.items():
            if _key(group_name) == candidate_key and _has_all_phase_tasks(phases):
                return copy.deepcopy(phases)

    if label == "career":
        return _build_fallback_career_group(requested_text)
    if label == "role":
        return _build_fallback_role_group(requested_text)

    available = sorted(group for group, phases in groups.items() if _has_all_phase_tasks(phases))
    raise FixedTaskLibraryError(
        f"No fixed {label} task group matched '{requested_text}'. "
        f"Available fixed {label} groups: {', '.join(available) or 'none'}."
    )


def _select_soft_skill_group(
    groups: Mapping[str, Dict[str, List[Dict[str, Any]]]],
    soft_skills: Sequence[str],
) -> Dict[str, List[Dict[str, Any]]]:
    if "__default__" in groups and _has_all_phase_tasks(groups["__default__"]):
        return copy.deepcopy(groups["__default__"])

    for soft_skill in soft_skills:
        try:
            return _select_group(groups, soft_skill, SOFT_SKILL_ALIASES, "soft_skill")
        except FixedTaskLibraryError:
            continue
    return _select_group(groups, "Communication", SOFT_SKILL_ALIASES, "soft_skill")


def _has_all_phase_tasks(phases: Mapping[str, Sequence[Dict[str, Any]]]) -> bool:
    return all(bool(phases.get(phase_id)) for phase_id in PHASE_IDS)


def _build_fallback_role_group(role: str) -> Dict[str, List[Dict[str, Any]]]:
    role_name = _text(ROLE_ALIASES.get(_key(role)) or role or "Selected Role")
    skills = _role_skills_for_requested(role_name)
    phases: Dict[str, List[Dict[str, Any]]] = {}
    cursor = 0
    for phase_index, phase_id in enumerate(PHASE_IDS, start=1):
        tasks: List[Dict[str, Any]] = []
        for task_index in range(1, EXPECTED_TASK_COUNTS["role"] + 1):
            skill = skills[cursor % len(skills)]
            cursor += 1
            tasks.append(
                {
                    "title": f"Practice {skill} for the {role_name} path in a phase {phase_index} portfolio task.",
                    "type": "role",
                    "skillLamp": skill,
                    "resources": _fallback_resources(skill=skill, context=role_name, source_type="role"),
                }
            )
        phases[phase_id] = tasks
    return phases


def _build_fallback_career_group(career: str) -> Dict[str, List[Dict[str, Any]]]:
    career_name = _text(CAREER_ALIASES.get(_key(career)) or career or "Selected Career")
    skills = _career_skills_for_requested(career_name)
    phases: Dict[str, List[Dict[str, Any]]] = {}
    cursor = 0
    for phase_index, phase_id in enumerate(PHASE_IDS, start=1):
        tasks: List[Dict[str, Any]] = []
        for task_index in range(1, EXPECTED_TASK_COUNTS["career"] + 1):
            skill = skills[cursor % len(skills)]
            cursor += 1
            tasks.append(
                {
                    "title": f"Build {skill} foundations for the {career_name} career path in phase {phase_index}.",
                    "type": "career",
                    "skillLamp": skill,
                    "resources": _fallback_resources(skill=skill, context=career_name, source_type="career"),
                }
            )
        phases[phase_id] = tasks
    return phases


def _fallback_resources(*, skill: str, context: str, source_type: str) -> List[Dict[str, str]]:
    return _resources_for_task(
        [],
        skill=skill,
        context=context,
        source_type=source_type,
    )


def _career_skills_for_requested(career: str) -> List[str]:
    wanted_keys = {_key(career)}
    alias = CAREER_ALIASES.get(_key(career))
    if alias:
        wanted_keys.add(_key(alias))

    for career_name, skills in CAREER_CATEGORY_SKILLS.items():
        if _key(career_name) in wanted_keys:
            return [_text(skill) for skill in skills if _text(skill)] or [career]

    fallback = [
        career,
        "Project Documentation",
        "Problem Solving",
        "Git / GitHub",
        "Portfolio Building",
        "Technical Writing",
        "Presentation Skills",
        "Time Management",
    ]
    return [_text(skill) for skill in fallback if _text(skill)]


def _role_skills_for_requested(role: str) -> List[str]:
    wanted_keys = {_key(role)}
    alias = ROLE_ALIASES.get(_key(role))
    if alias:
        wanted_keys.add(_key(alias))

    for roles in ROLE_SKILLS.values():
        for role_name, skills in roles.items():
            if _key(role_name) in wanted_keys:
                return [_text(skill) for skill in skills if _text(skill)] or [role]

    fallback = [
        role,
        "Project Documentation",
        "Git / GitHub",
        "Problem Solving",
        "Communication",
        "Portfolio Building",
        "Technical Writing",
        "Presentation Skills",
        "Time Management",
    ]
    return [_text(skill) for skill in fallback if _text(skill)]


def _validate_fixed_phase_tasks(phases: Mapping[str, Sequence[Mapping[str, Any]]]) -> None:
    all_tasks = [task for phase_id in PHASE_IDS for task in phases.get(phase_id, [])]
    if len(all_tasks) != TOTAL_FIXED_TASKS:
        raise FixedTaskLibraryError(f"Roadmap must contain exactly {TOTAL_FIXED_TASKS} fixed tasks.")

    for phase_id in PHASE_IDS:
        tasks = list(phases.get(phase_id) or [])
        if len(tasks) != 16:
            raise FixedTaskLibraryError(f"{phase_id} must contain exactly 16 tasks.")
        actual_order = [task.get("type") for task in tasks]
        if actual_order != PHASE_TASK_ORDER:
            raise FixedTaskLibraryError(f"{phase_id} has an invalid fixed task order: {actual_order}")

    for task in all_tasks:
        if task.get("type") not in TASK_TYPES:
            raise FixedTaskLibraryError(f"Invalid fixed task type: {task.get('type')}")
        if len(task.get("resources") or []) != 3:
            raise FixedTaskLibraryError(f"Task must contain exactly 3 resources: {task.get('title')}")
        for field in ("title", "skillLamp"):
            if not _text(task.get(field)):
                raise FixedTaskLibraryError(f"Task missing {field}: {task!r}")


def _text(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def _key(value: Any) -> str:
    return re.sub(r"[^a-z0-9#+]+", "", str(value or "").casefold())


DEPARTMENT_ALIASES = {
    "networks": "Network",
    "network": "Network",
    "information systems": "Information System",
    "informationsystems": "Information System",
    "information system": "Information System",
    "informationsystem": "Information System",
    "software engineering": "Computer Science",
    "softwareengineering": "Computer Science",
}

CAREER_ALIASES = {
    "software engineering": "Software Development",
    "softwareengineering": "Software Development",
    "software development": "Software Development",
    "softwaredevelopment": "Software Development",
    "full stack development": "Software Development",
    "fullstackdevelopment": "Software Development",
    "cyber security": "Cybersecurity",
    "cybersecurity": "Cybersecurity",
    "network": "Networks",
    "networks": "Networks",
    "information system": "Information Systems",
    "informationsystem": "Information Systems",
    "information systems": "Information Systems",
    "informationsystems": "Information Systems",
    "uiux design": "UI/UX Design",
    "uiuxdesign": "UI/UX Design",
    "ui/ux design": "UI/UX Design",
    "ui/uxdesign": "UI/UX Design",
    "artificial intelligence": "Artificial Intelligence",
    "artificialintelligence": "Artificial Intelligence",
    "ai": "Artificial Intelligence",
}

ROLE_ALIASES = {
    "front end developer": "Frontend Developer",
    "front-end developer": "Frontend Developer",
    "frontend developer": "Frontend Developer",
    "frontenddeveloper": "Frontend Developer",
    "fullstack developer": "Full Stack Developer",
    "full stack developer": "Full Stack Developer",
    "backend developer": "Backend Developer",
    "backenddeveloper": "Backend Developer",
    "software tester qa": "Software Tester QA",
    "software tester / qa": "Software Tester QA",
    "softwaretesterqa": "Software Tester QA",
    "qa tester": "Software Tester QA",
}

SOFT_SKILL_ALIASES = {
    "time management": "Time Management",
    "timemanagement": "Time Management",
    "problem solving": "Problem Solving",
    "problemsolving": "Problem Solving",
    "project management": "Project Management",
    "projectmanagement": "Project Management",
}

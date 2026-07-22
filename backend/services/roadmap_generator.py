from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from typing import Any, Dict, Iterable, List, Sequence

from backend.rules.roadmap_phases import ROADMAP_PHASES
from backend.rules.roadmap_task_distribution import EXPECTED_SOURCE_DISTRIBUTION, PHASE_TASK_ORDER, TOTAL_GENERATED_TASKS
from backend.rules.role_skills import (
    CAREER_CATEGORY_SKILLS,
    DEPARTMENT_SKILLS,
    ROLE_SKILLS,
    SOFT_SKILLS,
    canonical_skill_name,
    missing_skills_for_path,
)
from backend.rules.task_library import PHASE_IDS, TASKS_ROOT, build_fixed_roadmap_tasks


SKILL_KEYWORDS = {
    "softwaredevelopmentlifecycle": ["sdlc", "lifecycle", "planning", "release"],
    "programmingfundamentals": ["programming", "program", "code", "input", "output", "loops", "conditions", "functions"],
    "objectorientedprogramming": ["object", "class", "classes", "oop", "inheritance", "encapsulation"],
    "datastructures": ["array", "list", "stack", "queue", "tree", "graph", "data structure"],
    "algorithmicthinking": ["algorithm", "algorithms", "flowchart", "logic", "problem solving", "steps"],
    "cleancode": ["clean", "refactor", "quality", "organize", "structure"],
    "debugging": ["debug", "bug", "error", "fix"],
    "gitgithub": ["git", "github", "repository", "commit", "readme"],
    "deploymentbasics": ["deploy", "deployment", "hosting", "release", "publish"],
    "serverdeploymentbasics": ["deploy", "deployment", "server", "hosting"],
    "projectdocumentation": ["documentation", "document", "readme", "markdown", "explain"],
    "technicalwriting": ["documentation", "document", "writing", "report", "explain"],
    "restapis": ["api", "apis", "rest", "http", "method", "methods", "endpoint", "request", "response", "get", "post", "put", "patch", "delete", "postman", "thunder"],
    "apiintegration": ["api", "apis", "integration", "request", "response"],
    "apitestingbasics": ["api", "postman", "endpoint", "status"],
    "apisecurity": ["api security", "token", "jwt", "secure", "owasp"],
    "databases": ["database", "databases", "data", "table", "model"],
    "databasebasics": ["database", "table", "record", "relationship", "erd"],
    "databasefundamentals": ["database", "backup", "restore", "permission", "maintenance"],
    "databaseintegration": ["database", "integration", "connect"],
    "databasedesignbasics": ["database", "design", "schema", "relationship", "erd"],
    "sql": ["sql", "query", "queries", "join", "joins", "postgresql", "sqlite", "relational"],
    "authentication": ["authentication", "login", "register", "password", "jwt", "session"],
    "authorization": ["authorization", "role", "access control", "permission"],
    "backendframeworks": ["backend", "server", "node", "express", "fastapi", "framework"],
    "softwaretestingbasics": ["testing", "test", "qa", "quality"],
    "testcases": ["test case", "test cases", "expected result"],
    "bugreporting": ["bug", "defect", "report"],
    "manualtesting": ["manual", "test"],
    "functionaltesting": ["functional", "test"],
    "regressiontesting": ["regression", "test"],
    "uitesting": ["ui", "test", "visual"],
    "uidesignprinciples": ["ui", "interface", "visual", "layout", "color", "typography"],
    "uxfundamentals": ["ux", "user", "persona", "flow", "research"],
    "figma": ["figma", "prototype", "wireframe"],
    "machinelearningbasics": ["machine learning", "model", "prediction", "scikit", "accuracy"],
    "modeltraining": ["train", "training", "model"],
    "modelevaluation": ["evaluation", "accuracy", "metrics", "compare"],
    "datapreprocessing": ["preprocess", "clean", "dataset", "csv", "pandas"],
    "datavisualization": ["visualize", "chart", "matplotlib", "dashboard"],
    "cybersecurityfundamentals": ["cyber", "security", "threat", "attack"],
    "networksecuritybasics": ["network security", "firewall", "secure"],
    "networkingfundamentals": ["network", "router", "switch", "packet", "ip"],
    "ipaddressing": ["ip", "address", "host", "broadcast"],
    "subnetting": ["subnet", "subnetting"],
    "routingbasics": ["routing", "router", "route"],
    "switchingbasics": ["switching", "switch", "vlan"],
    "cloudcomputingfundamentals": ["cloud", "aws", "azure", "gcp"],
    "clouddeployment": ["deploy", "deployment", "cloud"],
    "communication": ["communication", "explain", "present", "teammate"],
    "teamwork": ["team", "collaborate", "teamwork"],
    "teamcommunication": ["team", "communication", "meeting"],
    "timemanagement": ["time", "weekly", "plan", "calendar", "priorities"],
    "problemsolving": ["problem", "solve", "steps", "logic"],
    "analyticalthinking": ["analysis", "analyze", "logic", "patterns"],
    "criticalthinking": ["evaluate", "decision", "tradeoff", "reasoning"],
    "leadership": ["leadership", "lead", "decision", "ownership"],
    "adaptability": ["adapt", "change", "feedback", "iteration"],
    "projectmanagementbasics": ["project", "plan", "deadline", "checkpoint", "trello"],
    "presentationskills": ["presentation", "presenting", "interview", "portfolio review"],
}


def generate_rule_based_roadmap(
    student: Dict[str, Any],
    required_skills: Sequence[str] | None = None,
    missing_skills: Sequence[str] | None = None,
    selected_skills: Sequence[str] | None = None,
) -> Dict[str, Any]:
    desired_career_path = _text(student.get("desired_career_path") or student.get("preferred_track") or "Software Development")
    preferred_job_role = _first(student.get("preferred_job_roles")) or _text(student.get("desired_job_role") or student.get("dream_job"))
    department = _text(student.get("department") or "Computer Science")
    soft_skills = _clean_list(student.get("soft_skills")) or ["Communication"]
    selected = _clean_list(selected_skills) if selected_skills is not None else _clean_list(student.get("technical_skills"))

    if required_skills is None or missing_skills is None:
        try:
            skill_result = missing_skills_for_path(
                department=department,
                career_path=desired_career_path,
                preferred_job_role=preferred_job_role or desired_career_path,
                selected_skills=selected,
                soft_skills=soft_skills,
            )
            required = skill_result["required_skills"]
            missing = skill_result["missing_skills"]
        except Exception:
            required = _fallback_required_skills(desired_career_path, preferred_job_role, selected)
            selected_keys = {_skill_key(skill) for skill in [*selected, *soft_skills]}
            missing = [skill for skill in required if _skill_key(skill) not in selected_keys]
    else:
        required = _unique(required_skills)
        missing = _unique(missing_skills)

    if not preferred_job_role:
        preferred_job_role = desired_career_path
    if not required:
        required = _fallback_required_skills(desired_career_path, preferred_job_role, selected)
        if not missing:
            selected_keys = {_skill_key(skill) for skill in [*selected, *soft_skills]}
            missing = [skill for skill in required if _skill_key(skill) not in selected_keys]

    fixed_tasks = build_fixed_roadmap_tasks(
        department=department,
        career=desired_career_path,
        role=preferred_job_role,
        soft_skills=soft_skills,
    )
    fixed_tasks = _assign_skill_lamps(
        fixed_tasks=fixed_tasks,
        department=department,
        career_path=desired_career_path,
        preferred_job_role=preferred_job_role,
        soft_skills=soft_skills,
        required_skills=required,
    )
    duration = calculate_roadmap_duration(student)
    phases = _build_phases(
        student_id=_text(student.get("student_id")),
        fixed_tasks=fixed_tasks,
        duration=duration,
    )
    roadmap_skills = _unique(task["skillLamp"] for phase in phases for task in phase["tasks"] if task.get("skillLamp"))
    learned_skills: List[str] = []
    missing_skills_for_tasks = list(roadmap_skills)

    roadmap = {
        "student_id": student.get("student_id"),
        "desired_career_path": desired_career_path,
        "career_path": desired_career_path,
        "preferred_job_role": preferred_job_role,
        "department": department,
        "soft_skills": soft_skills,
        "required_skills": roadmap_skills,
        "related_skills": roadmap_skills,
        "selected_skills": list(selected),
        "learned_skills": learned_skills,
        "missing_skills": missing_skills_for_tasks,
        "roadmap_duration": duration["label"],
        "duration_months": duration["months"],
        "duration_basis": duration["basis"],
        "schedule": duration,
        "task_source": str(TASKS_ROOT),
        "task_source_distribution": dict(Counter(task["type"] for phase in phases for task in phase["tasks"])),
        "expected_task_source_distribution": EXPECTED_SOURCE_DISTRIBUTION,
        "total_tasks": TOTAL_GENERATED_TASKS,
        "completed_tasks": 0,
        "overall_progress": 0,
        "skill_progress": _skill_progress_from_phases(phases),
        "phases": phases,
        "summary": {
            "goal_6_months": student.get("goal_6_months"),
            "goal_2_years": student.get("goal_2_years"),
            "why_this_career": student.get("why_this_career"),
            "motivation_only": True,
        },
    }
    _validate_roadmap(roadmap)
    return roadmap


def calculate_roadmap_duration(student: Dict[str, Any]) -> Dict[str, Any]:
    daily_hours = _positive_int(student.get("daily_learning_hours") or student.get("daily_hours"), default=2, minimum=1, maximum=24)
    days_per_week = _positive_int(student.get("weekly_days") or student.get("days_per_week"), default=5, minimum=1, maximum=7)
    learning_speed = _text(student.get("learning_speed") or "Normal")
    speed_multiplier = _speed_multiplier(learning_speed)
    weekly_hours = daily_hours * days_per_week
    adjusted_weekly_capacity = max(1.0, weekly_hours * speed_multiplier)
    total_effort_hours = 640
    months = math.ceil(total_effort_hours / adjusted_weekly_capacity / 4.33)
    months = max(6, min(24, months))
    total_weeks = max(26, min(104, math.ceil(months * 4.33)))
    estimated_hours_per_task = max(4, math.ceil(total_effort_hours / TOTAL_GENERATED_TASKS))

    return {
        "label": _duration_label(months),
        "months": months,
        "total_weeks": total_weeks,
        "weekly_load_hours": weekly_hours,
        "daily_learning_hours": daily_hours,
        "days_per_week": days_per_week,
        "learning_speed": learning_speed,
        "speed_multiplier": speed_multiplier,
        "estimated_total_effort_hours": total_effort_hours,
        "estimated_hours_per_task": estimated_hours_per_task,
        "basis": (
            f"Estimated from {learning_speed} learning speed, {daily_hours} daily hour(s), "
            f"and {days_per_week} day(s) per week. These fields schedule fixed tasks only."
        ),
    }


def apply_roadmap_progress(roadmap: Dict[str, Any], progress: Dict[str, Any]) -> Dict[str, Any]:
    updated = dict(roadmap or {})
    completed_ids = {str(item) for item in progress.get("completed_item_ids") or []}
    committed_phase_ids = {str(item) for item in progress.get("committed_phase_ids") or []}
    requested_completed = _positive_int(progress.get("completed_count"), default=0, minimum=0, maximum=10_000)
    requested_total = _positive_int(progress.get("total_count"), default=0, minimum=0, maximum=10_000)
    requested_overall = _positive_int(progress.get("overall_progress"), default=0, minimum=0, maximum=100)
    mark_every_task_complete = (requested_total > 0 and requested_completed >= requested_total) or requested_overall >= 100
    completed_count = 0
    total_count = 0

    phases = []
    for phase in updated.get("phases") or []:
        if not isinstance(phase, dict):
            phases.append(phase)
            continue

        phase_copy = dict(phase)
        phase_id = str(phase_copy.get("phase_id") or phase_copy.get("id") or "")
        phase_is_committed = phase_id in committed_phase_ids or mark_every_task_complete
        tasks = []
        for task in phase_copy.get("tasks") or []:
            if not isinstance(task, dict):
                tasks.append(task)
                continue
            task_copy = dict(task)
            total_count += 1
            done = phase_is_committed or str(task_copy.get("task_id") or task_copy.get("id")) in completed_ids
            task_copy["completed"] = done
            task_copy["status"] = "completed" if done else "not_started"
            if done:
                completed_count += 1
            tasks.append(task_copy)

        phase_total = len([task for task in tasks if isinstance(task, dict)])
        phase_completed = len([task for task in tasks if isinstance(task, dict) and task.get("completed")])
        phase_copy["tasks"] = tasks
        phase_copy["completed_tasks"] = phase_completed
        phase_copy["total_tasks"] = phase_total or phase_copy.get("total_tasks", 0)
        phase_copy["phase_progress"] = round((phase_completed / phase_total) * 100) if phase_total else 0
        phase_copy["progress_text"] = f"{phase_completed} of {phase_total or 16} completed"
        if phase_is_committed or (phase_total and phase_completed == phase_total):
            phase_copy["status"] = "completed"
        elif phase_completed:
            phase_copy["status"] = "in_progress"
        else:
            phase_copy["status"] = "not_started"
        phases.append(phase_copy)

    updated["phases"] = phases
    updated["completed_tasks"] = completed_count
    updated["total_tasks"] = total_count or updated.get("total_tasks", TOTAL_GENERATED_TASKS)
    updated["overall_progress"] = round((completed_count / total_count) * 100) if total_count else 0
    updated["skill_progress"] = _skill_progress_from_phases(phases)
    return updated


def _build_phases(
    *,
    student_id: str,
    fixed_tasks: Dict[str, List[Dict[str, Any]]],
    duration: Dict[str, Any],
) -> List[Dict[str, Any]]:
    task_schedule = _task_schedule(duration["total_weeks"])
    all_fixed = [task for phase_id in PHASE_IDS for task in fixed_tasks[phase_id]]
    lamp_counts = Counter(task["skillLamp"] for task in all_fixed)
    phases = []
    task_cursor = 0

    for phase_definition in ROADMAP_PHASES:
        phase_id = str(phase_definition["phase_id"])
        phase_tasks = []
        for task_number, template in enumerate(fixed_tasks[phase_id], start=1):
            task_cursor += 1
            scheduled = task_schedule[task_cursor - 1]
            phase_tasks.append(
                _build_task(
                    student_id=student_id,
                    phase_id=phase_id,
                    phase_name=str(phase_definition["phase_name"]),
                    task_number=task_number,
                    global_task_number=task_cursor,
                    template=template,
                    scheduled=scheduled,
                    estimated_hours=duration["estimated_hours_per_task"],
                    lamp_counts=lamp_counts,
                )
            )

        phases.append(
            {
                "phase_id": phase_id,
                "id": phase_id,
                "phase_name": phase_definition["phase_name"],
                "phase_order": phase_definition["phase_order"],
                "title": f"Phase {phase_definition['phase_order']}: {phase_definition['phase_name']}",
                "tag": phase_definition["phase_name"],
                "subtitle": "0 of 16 completed",
                "duration": _duration_text(phase_tasks[0]["schedule"]["start_week"], phase_tasks[-1]["schedule"]["end_week"]),
                "summary": "",
                "description": "",
                "purpose": phase_definition["purpose"],
                "total_tasks": len(phase_tasks),
                "completed_tasks": 0,
                "phase_progress": 0,
                "progress_text": "0 of 16 completed",
                "status": "not_started",
                "skills": _phase_skills(phase_tasks),
                "actions": [task["title"] for task in phase_tasks],
                "tasks": phase_tasks,
                "courses": [],
                "projects": [],
                "links": [],
            }
        )
    return phases


def _build_task(
    *,
    student_id: str,
    phase_id: str,
    phase_name: str,
    task_number: int,
    global_task_number: int,
    template: Dict[str, Any],
    scheduled: Dict[str, int],
    estimated_hours: int,
    lamp_counts: Counter[str],
) -> Dict[str, Any]:
    task_id = f"{student_id or 'student'}:{phase_id}:task{task_number:02d}"
    title = _text(template["title"])
    task_type = _text(template["type"])
    skill_lamp = _text(template["skillLamp"])
    resources = [
        {
            "title": _text(resource.get("title")),
            "url": _text(resource.get("url")),
            "type": _text(resource.get("type")),
        }
        for resource in template.get("resources", [])
    ]

    return {
        "title": title,
        "type": task_type,
        "skillLamp": skill_lamp,
        "resources": resources,
        "task_id": task_id,
        "id": task_id,
        "phase_id": phase_id,
        "phase_name": phase_name,
        "task_number": task_number,
        "global_task_number": global_task_number,
        "task_title": title,
        "task_type": task_type,
        "related_skill": skill_lamp,
        "source_field": task_type,
        "progress_impact": max(1, math.ceil(100 / max(1, lamp_counts[skill_lamp]))),
        "estimated_duration": f"{estimated_hours} study hours",
        "schedule": {
            "start_week": scheduled["start_week"],
            "end_week": scheduled["end_week"],
        },
        "completed": False,
        "status": "not_started",
    }


def _skill_progress_from_phases(phases: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    rows: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"name": "", "done": 0, "total": 0, "tasks": []})
    for phase in phases:
        phase_title = _text(phase.get("title") or phase.get("phase_name") or "Roadmap Phase")
        for task in phase.get("tasks") or []:
            if not isinstance(task, dict):
                continue
            lamp = _text(task.get("skillLamp") or task.get("related_skill"))
            if not lamp:
                continue
            key = _skill_key(lamp)
            rows[key]["name"] = lamp
            rows[key]["total"] += 1
            rows[key]["tasks"].append(f"{phase_title}: {_text(task.get('title') or task.get('task_title'))}")
            if task.get("completed") or task.get("status") == "completed":
                rows[key]["done"] += 1

    output = []
    for row in rows.values():
        total = int(row["total"])
        done = int(row["done"])
        progress_value = round((done / total) * 100) if total else 0
        output.append(
            {
                "name": row["name"],
                "progress": progress_value,
                "status": "Learned" if progress_value >= 100 else "Missing",
                "tasks": _unique(row["tasks"])[:6],
            }
        )
    return sorted(output, key=lambda item: (item["status"] == "Learned", item["name"].casefold()))


def _initial_skill_progress(
    learned_skills: Sequence[str],
    missing_skills: Sequence[str],
    phases: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    rows: Dict[str, Dict[str, Any]] = {}

    def add_skill(name: Any, progress: int, tasks: Sequence[str] | None = None) -> None:
        text = _text(name)
        key = _skill_key(text)
        if not key:
            return
        existing = rows.get(key)
        if not existing:
            rows[key] = {"name": text, "progress": progress, "tasks": list(tasks or [])}
            return
        existing["progress"] = max(int(existing.get("progress") or 0), progress)
        existing["tasks"] = _unique([*existing.get("tasks", []), *(tasks or [])])[:6]

    for skill in learned_skills:
        add_skill(skill, 100)
    for skill in missing_skills:
        add_skill(skill, 0)
    for row in _skill_progress_from_phases(phases):
        add_skill(row.get("name"), int(row.get("progress") or 0), row.get("tasks") or [])

    output = []
    for row in rows.values():
        progress_value = max(0, min(100, int(row.get("progress") or 0)))
        output.append(
            {
                "name": row["name"],
                "progress": progress_value,
                "status": "Learned" if progress_value >= 100 else "Missing",
                "tasks": row.get("tasks", [])[:6],
            }
        )
    return sorted(output, key=lambda item: (item["status"] == "Learned", item["name"].casefold()))


def _task_schedule(total_weeks: int) -> List[Dict[str, int]]:
    schedule = []
    for index in range(TOTAL_GENERATED_TASKS):
        start_week = max(1, math.floor(index * total_weeks / TOTAL_GENERATED_TASKS) + 1)
        end_week = max(start_week, math.floor((index + 1) * total_weeks / TOTAL_GENERATED_TASKS))
        schedule.append({"start_week": start_week, "end_week": end_week})
    return schedule


def _validate_roadmap(roadmap: Dict[str, Any]) -> None:
    tasks = [task for phase in roadmap["phases"] for task in phase["tasks"]]
    if len(roadmap["phases"]) != 5:
        raise ValueError("Roadmap must contain exactly 5 phases.")
    if len(tasks) != TOTAL_GENERATED_TASKS:
        raise ValueError(f"Roadmap must contain exactly {TOTAL_GENERATED_TASKS} fixed tasks.")
    if Counter(task["type"] for task in tasks) != Counter(EXPECTED_SOURCE_DISTRIBUTION):
        raise ValueError(f"Invalid roadmap task distribution: {dict(Counter(task['type'] for task in tasks))}")

    for phase in roadmap["phases"]:
        phase_tasks = phase["tasks"]
        if len(phase_tasks) != 16:
            raise ValueError(f"{phase['phase_id']} must contain exactly 16 fixed tasks.")
        if [task["type"] for task in phase_tasks] != PHASE_TASK_ORDER:
            raise ValueError(f"{phase['phase_id']} has an invalid task order.")
        counts = Counter(task["type"] for task in phase_tasks)
        if counts != Counter({"department": 2, "career": 4, "role": 9, "soft_skill": 1}):
            raise ValueError(f"{phase['phase_id']} has an invalid type distribution.")

    for task in tasks:
        for field in ("title", "type", "skillLamp"):
            if not _text(task.get(field)):
                raise ValueError(f"{task.get('task_id')} is missing {field}.")
        if task["type"] not in {"department", "career", "role", "soft_skill"}:
            raise ValueError(f"{task.get('task_id')} has invalid task type {task['type']}.")
        resources = task.get("resources")
        if not isinstance(resources, list) or len(resources) != 3:
            raise ValueError(f"{task.get('task_id')} must include exactly 3 resources.")


def _phase_skills(tasks: Sequence[Dict[str, Any]]) -> List[str]:
    return _unique(task["skillLamp"] for task in tasks if task.get("skillLamp"))


def _assign_skill_lamps(
    *,
    fixed_tasks: Dict[str, List[Dict[str, Any]]],
    department: str,
    career_path: str,
    preferred_job_role: str,
    soft_skills: Sequence[str],
    required_skills: Sequence[str],
) -> Dict[str, List[Dict[str, Any]]]:
    department_skills = _lookup_list(DEPARTMENT_SKILLS, department)
    career_skills = _lookup_list(CAREER_CATEGORY_SKILLS, career_path)
    role_skills = _lookup_nested_list(ROLE_SKILLS, career_path, preferred_job_role)
    selected_soft = _unique(canonical_skill_name(skill) for skill in soft_skills if canonical_skill_name(skill))
    if not selected_soft:
        selected_soft = ["Communication"]
    soft_skill_pool = _unique(
        skill
        for skill in [*selected_soft, *SOFT_SKILLS]
        if skill in set(SOFT_SKILLS) or _skill_key(skill) in {_skill_key(item) for item in SOFT_SKILLS}
    )

    pools = {
        "department": department_skills or list(required_skills),
        "career": career_skills or list(required_skills),
        "role": role_skills or list(required_skills),
        "soft_skill": soft_skill_pool or selected_soft,
    }
    output: Dict[str, List[Dict[str, Any]]] = {}
    counters: Counter[str] = Counter()

    for phase_id, tasks in fixed_tasks.items():
        output[phase_id] = []
        for task in tasks:
            task_type = _text(task.get("type"))
            pool = _unique(pools.get(task_type) or required_skills)
            index = counters[task_type]
            counters[task_type] += 1
            updated = dict(task)
            updated["skillLamp"] = _template_skill_lamp(task) or _resolve_skill_lamp(task, pool, index)
            output[phase_id].append(updated)
    return output


def _template_skill_lamp(task: Dict[str, Any]) -> str:
    lamp = _text(task.get("skillLamp"))
    if not lamp or lamp.casefold() == "none":
        return ""
    return canonical_skill_name(lamp)


def _resolve_skill_lamp(task: Dict[str, Any], candidates: Sequence[str], fallback_index: int) -> str:
    clean_candidates = _unique(canonical_skill_name(candidate) for candidate in candidates if canonical_skill_name(candidate))
    if not clean_candidates:
        return _text(task.get("skillLamp") or "Professional Growth")

    text = _search_text(task.get("title"), task.get("skillLamp"))
    scored = sorted(
        ((_skill_match_score(candidate, text), order, candidate) for order, candidate in enumerate(clean_candidates)),
        key=lambda item: (-item[0], item[1]),
    )
    if scored and scored[0][0] > 0:
        return scored[0][2]
    return clean_candidates[fallback_index % len(clean_candidates)]


def _skill_match_score(candidate: str, text: str) -> int:
    key = _skill_key(candidate)
    score = 0
    keywords = set(_skill_words(candidate))
    keywords.update(SKILL_KEYWORDS.get(key, []))
    for keyword in keywords:
        clean = _text(keyword).casefold()
        if not clean:
            continue
        if len(clean) <= 3:
            if re.search(rf"(?<![a-z0-9#+]){re.escape(clean)}(?![a-z0-9#+])", text):
                score += 2
            continue
        if clean in text:
            score += 3
    candidate_text = replace_skill_separators(candidate).casefold()
    if candidate_text:
        if len(candidate_text) <= 3:
            if re.search(rf"(?<![a-z0-9#+]){re.escape(candidate_text)}(?![a-z0-9#+])", text):
                score += 8
        elif candidate_text in text:
            score += 8
    return score


def _skill_words(value: str) -> List[str]:
    return [
        word
        for word in re.split(r"[^a-zA-Z0-9#+]+", str(value or "").casefold())
        if len(word) >= 3
    ]


def _search_text(*values: Any) -> str:
    return replace_skill_separators(" ".join(_text(value) for value in values)).casefold()


def replace_skill_separators(value: str) -> str:
    return re.sub(r"[/_\-]+", " ", str(value or ""))


def _lookup_list(mapping: Dict[str, List[str]], key: str) -> List[str]:
    wanted = _skill_key(key)
    for current_key, values in mapping.items():
        if _skill_key(current_key) == wanted:
            return list(values)
    return []


def _lookup_nested_list(mapping: Dict[str, Dict[str, List[str]]], outer_key: str, inner_key: str) -> List[str]:
    wanted_outer = _skill_key(outer_key)
    wanted_inner = _skill_key(inner_key)
    for current_outer, nested in mapping.items():
        if _skill_key(current_outer) != wanted_outer:
            continue
        for current_inner, values in nested.items():
            if _skill_key(current_inner) == wanted_inner:
                return list(values)
    return []


def _learned_required_skills(required: Sequence[str], missing: Sequence[str]) -> List[str]:
    missing_keys = {_skill_key(skill) for skill in missing}
    return [skill for skill in required if _skill_key(skill) not in missing_keys]


def _fallback_required_skills(desired_career_path: str, preferred_job_role: str, selected_skills: Sequence[str]) -> List[str]:
    values = [preferred_job_role, desired_career_path, *selected_skills]
    return _unique(value for value in values if value)


def _clean_list(value: Any) -> List[str]:
    if isinstance(value, list):
        raw = value
    elif isinstance(value, tuple) or isinstance(value, set):
        raw = list(value)
    elif value is None:
        raw = []
    else:
        raw = re.split(r"[,;\n|]+", str(value))
    return _unique(str(item).strip() for item in raw if str(item).strip() and str(item).strip().casefold() != "none")


def _unique(values: Iterable[Any]) -> List[str]:
    seen = set()
    output = []
    for value in values or []:
        text = _text(value)
        key = _skill_key(text)
        if text and key not in seen:
            seen.add(key)
            output.append(text)
    return output


def _first(value: Any) -> str:
    items = _clean_list(value)
    return items[0] if items else ""


def _text(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def _skill_key(value: Any) -> str:
    return re.sub(r"[^a-z0-9#+]+", "", str(value or "").casefold())


def _positive_int(value: Any, default: int, minimum: int, maximum: int) -> int:
    try:
        parsed = int(float(str(value)))
    except (TypeError, ValueError):
        parsed = default
    return max(minimum, min(maximum, parsed))


def _speed_multiplier(value: Any) -> float:
    text = str(value or "").casefold()
    if "fast" in text:
        return 1.25
    if "slow" in text:
        return 0.75
    return 1.0


def _duration_label(months: int) -> str:
    if months <= 12:
        return f"{months} months"
    return f"{months // 12} year{'s' if months // 12 > 1 else ''}" if months % 12 == 0 else f"{months // 12} year {months % 12} months"


def _duration_text(start_week: int, end_week: int) -> str:
    weeks = max(1, end_week - start_week + 1)
    return "1 week" if weeks == 1 else f"{weeks} weeks"

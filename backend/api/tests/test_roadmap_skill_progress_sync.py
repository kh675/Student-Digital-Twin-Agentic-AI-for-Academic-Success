from backend.api.main import _attach_progress, _progress_skill_key
from backend.rules.role_skills import ROLE_SKILLS
from backend.services.roadmap_generator import generate_rule_based_roadmap


DEPARTMENTS = [
    "Computer Science",
    "Artificial Intelligence",
    "Network",
    "Information System",
]


def _student(department: str, career: str, role: str) -> dict:
    return {
        "student_id": "test-student",
        "department": department,
        "desired_career_path": career,
        "preferred_job_roles": [role],
        "technical_skills": [],
        "soft_skills": ["Communication"],
        "daily_learning_hours": 2,
        "weekly_days": 5,
        "learning_speed": "Normal",
    }


def _tasks(roadmap: dict) -> list[dict]:
    return [task for phase in roadmap["phases"] for task in phase["tasks"]]


def _completed_progress(roadmap: dict, completed_tasks: list[dict]) -> dict:
    all_tasks = _tasks(roadmap)
    return {
        "student_id": "test-student",
        "overall_progress": round((len(completed_tasks) / len(all_tasks)) * 100),
        "completed_count": len(completed_tasks),
        "total_count": len(all_tasks),
        "skill_progress": [],
        "learned_skill_count": 0,
        "missing_skill_count": 0,
        "learned_skill_keys": [],
        "completed_item_ids": [task["task_id"] for task in completed_tasks],
        "committed_phase_ids": [phase["id"] for phase in roadmap["phases"]]
        if len(completed_tasks) == len(all_tasks)
        else [],
    }


def _sync(roadmap: dict, progress: dict) -> dict:
    return _attach_progress(
        {
            "digital_twin": {
                "roadmap": roadmap,
                "selected_skills": ["Unrelated External Skill"],
                "current_skills": ["Unrelated External Skill"],
                "soft_skills": ["Unrelated Soft Skill"],
            },
            "progress": progress,
        },
        progress,
    )


def test_completed_roadmap_has_zero_missing_skills_for_all_departments_careers_and_roles():
    checked = 0
    for department in DEPARTMENTS:
        for career, roles in ROLE_SKILLS.items():
            for role in roles:
                roadmap = generate_rule_based_roadmap(_student(department, career, role))
                tasks = _tasks(roadmap)
                result = _sync(roadmap, _completed_progress(roadmap, tasks))

                task_skill_keys = {
                    _progress_skill_key(task.get("skillLamp"))
                    for task in tasks
                    if task.get("skillLamp")
                }
                learned_skill_keys = set(result["progress"].get("learned_skill_keys") or [])
                task_skill_rows = [
                    row
                    for row in result["progress"].get("skill_progress", [])
                    if _progress_skill_key(row.get("name")) in task_skill_keys
                ]

                assert result["progress"]["overall_progress"] == 100
                assert result["progress"]["missing_skill_count"] == 0
                assert result["digital_twin"].get("missing_skills") == []
                assert result["digital_twin"]["roadmap"].get("missing_skills") == []
                assert result["progress"]["learned_skill_count"] == len(task_skill_keys)
                assert result["progress"]["learned_skill_count"] + result["progress"]["missing_skill_count"] == len(task_skill_keys)
                assert task_skill_keys.issubset(learned_skill_keys)
                assert task_skill_rows
                assert all(int(row.get("progress") or 0) == 100 for row in task_skill_rows)
                assert all(row.get("status") == "Learned" for row in task_skill_rows)
                assert "Unrelated External Skill" not in result["digital_twin"].get("learned_skills", [])
                assert "Unrelated External Skill" not in result["digital_twin"].get("missing_skills", [])
                checked += 1

    assert checked > 0


def test_partial_roadmap_missing_skills_are_only_incomplete_task_lamps():
    for department in DEPARTMENTS:
        for career, roles in ROLE_SKILLS.items():
            for role in roles:
                roadmap = generate_rule_based_roadmap(_student(department, career, role))
                tasks = _tasks(roadmap)
                result = _sync(roadmap, _completed_progress(roadmap, tasks[1:]))

                incomplete_skill_keys = {_progress_skill_key(tasks[0].get("skillLamp"))}
                missing_skill_keys = {
                    _progress_skill_key(skill)
                    for skill in result["digital_twin"].get("missing_skills", [])
                }

                assert missing_skill_keys.issubset(incomplete_skill_keys)
                all_skill_keys = {
                    _progress_skill_key(task.get("skillLamp"))
                    for task in tasks
                    if task.get("skillLamp")
                }
                assert result["progress"]["learned_skill_count"] + result["progress"]["missing_skill_count"] == len(all_skill_keys)


def test_committed_full_roadmap_marks_every_roadmap_skill_learned():
    roadmap = generate_rule_based_roadmap(_student("Computer Science", "UI/UX Design", "UI Designer"))
    tasks = _tasks(roadmap)
    task_skill_keys = {
        _progress_skill_key(task.get("skillLamp"))
        for task in tasks
        if task.get("skillLamp")
    }
    progress = {
        "student_id": "test-student",
        "overall_progress": 100,
        "completed_count": len(tasks),
        "total_count": len(tasks),
        "skill_progress": [],
        "learned_skill_count": 0,
        "missing_skill_count": 0,
        "learned_skill_keys": [],
        "completed_item_ids": [],
        "committed_phase_ids": [phase["id"] for phase in roadmap["phases"]],
    }
    result = _sync(roadmap, progress)

    learned_skill_keys = {
        _progress_skill_key(skill)
        for skill in result["digital_twin"].get("learned_skills", [])
    }
    assert result["progress"]["overall_progress"] == 100
    assert result["progress"]["missing_skill_count"] == 0
    assert result["digital_twin"].get("missing_skills") == []
    assert result["digital_twin"]["roadmap"].get("missing_skills") == []
    assert learned_skill_keys == task_skill_keys
    assert result["progress"]["learned_skill_count"] == len(task_skill_keys)
    assert result["progress"]["learned_skill_count"] + result["progress"]["missing_skill_count"] == len(task_skill_keys)

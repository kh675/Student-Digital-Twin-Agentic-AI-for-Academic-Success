from backend.api.config.input_options import CAREER_TRACKS, PREFERRED_JOB_ROLES_BY_CAREER_PATH
from backend.api.dt_pipeline import student_pipeline
from backend.api.utils.profile_normalizer import normalize_student_payload
from backend.rules.role_skills import ROLE_SKILLS


def _base_student() -> dict:
    return {
        "full_name": "Career Role Tester",
        "email": "career-role@example.com",
        "phone_number": "+201001234567",
        "department": "Computer Science",
        "academic_year": "Year 3",
        "academic_level": "Year 3",
        "gpa": 3.4,
        "languages": ["English"],
        "language_level_map": {"English": "Advanced"},
        "technical_skills": [],
        "soft_skills": ["Communication"],
        "daily_learning_hours": 2,
        "weekly_days": 5,
        "learning_speed": "Normal",
        "grad_year": 2027,
    }


def test_official_form_careers_and_roles_match_skill_taxonomy():
    assert list(PREFERRED_JOB_ROLES_BY_CAREER_PATH) == CAREER_TRACKS
    assert list(ROLE_SKILLS) == CAREER_TRACKS
    assert "Web Development" not in CAREER_TRACKS
    assert "Web App Development" not in CAREER_TRACKS
    assert "Software Engineering" not in CAREER_TRACKS

    for career in CAREER_TRACKS:
        assert list(ROLE_SKILLS[career]) == PREFERRED_JOB_ROLES_BY_CAREER_PATH[career]


def test_ui_ux_design_ui_designer_stays_ui_ux_everywhere(monkeypatch):
    monkeypatch.setattr(student_pipeline, "_url_is_reachable", lambda url: False)
    payload = {
        **_base_student(),
        "desired_career_path": "UI UX Design",
        "preferred_track": "Web Development",
        "preferred_job_roles": ["UI Designer"],
        "desired_job_role": "UI Designer",
    }

    normalized = normalize_student_payload(payload)
    result = student_pipeline.run_student_pipeline(normalized)
    roadmap = result["roadmap"]
    sections = result["result_sections"]
    phase0 = next(phase for phase in roadmap["phases"] if phase.get("id") == "phase0")
    confirmation = {item["label"]: item["value"] for item in phase0.get("confirmation_items", [])}

    assert normalized["desired_career_path"] == "UI/UX Design"
    assert normalized["preferred_track"] == "UI/UX Design"
    assert normalized["preferred_job_roles"] == ["UI Designer"]
    assert result["best_track"] == "UI/UX Design"
    assert result["target_track"] == "UI/UX Design"
    assert result["preferred_job_roles"] == ["UI Designer"]
    assert result["input_summary"]["desired_career_path"] == "UI/UX Design"
    assert roadmap["career_path"] == "UI/UX Design"
    assert roadmap["preferred_job_role"] == "UI Designer"
    assert sections["skills_readiness"]["target_track"] == "UI/UX Design"
    assert sections["career_matches"]["target_track"] == "UI/UX Design"
    assert confirmation["Career"] == "UI/UX Design"
    assert confirmation["Direction"] == "UI Designer"


def test_legacy_career_label_keeps_official_role_parent():
    payload = {
        **_base_student(),
        "desired_career_path": "Web Development",
        "preferred_track": "Web Development",
        "preferred_job_roles": ["UI Designer"],
        "desired_job_role": "UI Designer",
    }

    normalized = normalize_student_payload(payload)

    assert normalized["desired_career_path"] == "UI/UX Design"
    assert normalized["preferred_track"] == "UI/UX Design"
    assert normalized["preferred_job_roles"] == ["UI Designer"]

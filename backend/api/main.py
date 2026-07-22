import os
import re
import traceback
from datetime import datetime
from typing import Dict, Any
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import inspect, text
from sqlalchemy.exc import OperationalError

# Import StudentForm model
from backend.api.models.student_form_model import StudentForm

# Import pipeline and utilities
from backend.api.dt_pipeline.student_pipeline import repair_digital_twin_links, run_student_pipeline
from sqlalchemy.orm import Session

from backend.api.db.database import Base, engine, get_db
from backend.api.db.models import EmailVerificationCode, PasswordResetToken, StudentInput, StudentResult, User
from backend.api.dependencies.auth import get_current_active_user
from backend.api.routers.auth import router as auth_router
from backend.api.utils.storage import delete_student_storage, next_student_id, save_student_json, upsert_student_csv
from backend.api.utils.pdf_wrapper import generate_student_pdf
from backend.api.utils.career_role_normalizer import is_official_career, normalize_career, normalize_roles, role_parent_career
from backend.api.utils.profile_normalizer import normalize_student_payload
from backend.api.utils.meshy_avatar import build_meshy_avatar, delete_meshy_avatar_storage
from backend.api.config.input_options import get_input_options
from backend.services.roadmap_generator import apply_roadmap_progress

# Initialize FastAPI app
app = FastAPI(
    title="Digital Twin AI API",
    description="API for generating student digital twins based on input form data.",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)


class RoadmapProgressUpdate(BaseModel):
    student_id: str | None = None
    overall_progress: int = Field(default=0, ge=0, le=100)
    completed_count: int = Field(default=0, ge=0)
    total_count: int = Field(default=0, ge=0)
    skill_progress: list[dict[str, Any]] = Field(default_factory=list)
    learned_skill_count: int = Field(default=0, ge=0)
    missing_skill_count: int = Field(default=0, ge=0)
    learned_skill_keys: list[str] = Field(default_factory=list)
    completed_item_ids: list[str] = Field(default_factory=list)
    committed_phase_ids: list[str] = Field(default_factory=list)
    roadmap_signature: str | None = None


SAFE_PERSONAL_FIELDS = {
    "full_name",
    "date_of_birth",
    "age",
    "place_of_birth",
    "current_residence",
    "current_residence_code",
    "nationality",
    "nationality_code",
    "phone",
    "phone_number",
    "phone_country_iso",
    "phone_country_dial_code",
    "address",
    "city_governorate",
    "country",
    "country_code",
    "student_photo",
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
}

PHASE0_FIELD_ALIASES = {
    "FullName": ("full_name", "name"),
    "Email": ("email",),
    "DateOfBirth": ("date_of_birth",),
    "PlaceOfBirth": ("place_of_birth",),
    "CurrentResidence": ("current_residence",),
    "Nationality": ("nationality",),
    "PhoneNumber": ("phone_number", "phone"),
    "Address": ("address",),
    "CityGovernorate": ("city_governorate",),
    "Country": ("country",),
    "University": ("university",),
    "Department": ("department",),
    "AcademicYear": ("academic_year", "academic_level"),
    "GPA": ("gpa",),
    "DesiredCareerPath": ("desired_career_path", "preferred_track"),
    "DailyLearningHours": ("daily_learning_hours", "daily_hours"),
    "DaysPerWeek": ("weekly_days",),
    "LearningSpeed": ("learning_speed",),
    "HeightCm": ("height_cm",),
}


@app.on_event("startup")
def create_tables():
    try:
        Base.metadata.create_all(bind=engine)
        apply_lightweight_migrations()
    except OperationalError as exc:
        raise RuntimeError(
            "PostgreSQL is not reachable. Start PostgreSQL and set DATABASE_URL, "
            "for example: postgresql://postgres:postgres@127.0.0.1:5432/student_digital_twin_db"
        ) from exc


def apply_lightweight_migrations():
    inspector = inspect(engine)
    user_columns = {column["name"] for column in inspector.get_columns("users")}
    with engine.begin() as conn:
        if "email_verified" not in user_columns:
            conn.execute(text("ALTER TABLE users ADD COLUMN email_verified BOOLEAN NOT NULL DEFAULT TRUE"))
        for table_name in ("student_inputs", "student_results"):
            columns = {column["name"] for column in inspector.get_columns(table_name)}
            if "updated_at" not in columns:
                conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP"))
        conn.execute(text("""
            DELETE FROM student_inputs old
            USING student_inputs newer
            WHERE old.user_id = newer.user_id
              AND (
                newer.updated_at > old.updated_at
                OR (newer.updated_at = old.updated_at AND newer.id > old.id)
              )
        """))
        conn.execute(text("""
            DELETE FROM student_results old
            USING student_results newer
            WHERE old.user_id = newer.user_id
              AND (
                newer.updated_at > old.updated_at
                OR (newer.updated_at = old.updated_at AND newer.id > old.id)
              )
        """))
        conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS uq_student_inputs_user_id ON student_inputs (user_id)"))
        conn.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS uq_student_results_user_id ON student_results (user_id)"))

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/input_options", summary="Get structured form input options")
def input_options() -> Dict[str, Any]:
    return get_input_options()


def _latest_result_for_user(db: Session, user_id: int) -> StudentResult | None:
    return (
        db.query(StudentResult)
        .filter(StudentResult.user_id == user_id)
        .order_by(StudentResult.updated_at.desc(), StudentResult.created_at.desc())
        .first()
    )


def _student_id_from_result(row: StudentResult | None) -> str | None:
    data = row.result_data if row else {}
    if not isinstance(data, dict):
        return None
    value = data.get("student_id")
    if value:
        return str(value)
    twin = data.get("digital_twin")
    if isinstance(twin, dict) and twin.get("student_id"):
        return str(twin["student_id"])
    return None


def _input_for_student(db: Session, user_id: int, student_id: str) -> StudentInput | None:
    return (
        db.query(StudentInput)
        .filter(StudentInput.user_id == user_id)
        .filter(StudentInput.input_data["student_id"].astext == student_id)
        .order_by(StudentInput.updated_at.desc(), StudentInput.created_at.desc())
        .first()
    )


def _current_input_for_user(db: Session, user_id: int, student_id: str | None = None) -> StudentInput | None:
    if student_id:
        row = _input_for_student(db, user_id, student_id)
        if row:
            return row
    return (
        db.query(StudentInput)
        .filter(StudentInput.user_id == user_id)
        .order_by(StudentInput.updated_at.desc(), StudentInput.created_at.desc())
        .first()
    )


def _empty_progress() -> Dict[str, Any]:
    return {
        "overall_progress": 0,
        "completed_count": 0,
        "total_count": 0,
        "skill_progress": [],
        "learned_skill_count": 0,
        "missing_skill_count": 0,
        "learned_skill_keys": [],
        "completed_item_ids": [],
        "committed_phase_ids": [],
    }


def _normalize_progress_payload(payload: RoadmapProgressUpdate) -> Dict[str, Any]:
    progress = _empty_progress()
    progress.update(
        {
            "student_id": payload.student_id,
            "overall_progress": payload.overall_progress,
            "completed_count": payload.completed_count,
            "total_count": payload.total_count,
            "skill_progress": payload.skill_progress,
            "learned_skill_count": payload.learned_skill_count,
            "missing_skill_count": payload.missing_skill_count,
            "learned_skill_keys": payload.learned_skill_keys,
            "completed_item_ids": payload.completed_item_ids,
            "committed_phase_ids": payload.committed_phase_ids,
            "roadmap_signature": payload.roadmap_signature,
            "updated_at": datetime.utcnow().isoformat(),
        }
    )
    return progress


def _attach_progress(result_data: Dict[str, Any], progress: Dict[str, Any]) -> Dict[str, Any]:
    updated = dict(result_data or {})
    digital_twin_source = updated.get("digital_twin")
    digital_twin = dict(digital_twin_source) if isinstance(digital_twin_source, dict) else {}
    roadmap = digital_twin.get("roadmap")
    if isinstance(roadmap, dict):
        roadmap = apply_roadmap_progress(roadmap, progress)
        progress["overall_progress"] = roadmap.get("overall_progress", progress.get("overall_progress", 0))
        progress["completed_count"] = roadmap.get("completed_tasks", progress.get("completed_count", 0))
        progress["total_count"] = roadmap.get("total_tasks", progress.get("total_count", 0))
        digital_twin["roadmap"] = roadmap
        digital_twin["roadmap_phases"] = roadmap.get("phases", [])
        updated["roadmap_phases"] = roadmap.get("phases", [])
    digital_twin["roadmap_progress"] = progress
    digital_twin["overall_progress"] = progress.get("overall_progress", 0)
    _sync_learned_and_missing_skills(digital_twin, progress)
    updated["digital_twin"] = digital_twin
    updated["progress"] = progress
    updated["overall_progress"] = progress.get("overall_progress", 0)
    return updated


def _progress_skill_key(value: Any) -> str:
    text = str(value or "").strip()
    if text.casefold() == "none":
        return ""
    return re.sub(r"[^a-z0-9#+]+", "", text.casefold())


def _unique_strings(values: Any) -> list[str]:
    output: list[str] = []
    seen: set[str] = set()
    if isinstance(values, str):
        values = [values]
    for value in values or []:
        text_value = str(value or "").strip()
        if not text_value or text_value.casefold() == "none":
            continue
        key = _progress_skill_key(text_value)
        if not key or key in seen:
            continue
        output.append(text_value)
        seen.add(key)
    return output


def _roadmap_skill_lamps(roadmap: Dict[str, Any]) -> list[str]:
    values: list[str] = []
    seen: set[str] = set()
    for phase in roadmap.get("phases") or []:
        if not isinstance(phase, dict):
            continue
        for task in phase.get("tasks") or []:
            if not isinstance(task, dict):
                continue
            lamp = str(task.get("skillLamp") or task.get("skill_lamp") or task.get("related_skill") or "").strip()
            key = _progress_skill_key(lamp)
            if not key or key in seen:
                continue
            values.append(lamp)
            seen.add(key)
    return values


def _roadmap_task_skill_progress(roadmap: Dict[str, Any]) -> list[Dict[str, Any]]:
    rows: Dict[str, Dict[str, Any]] = {}
    for phase in roadmap.get("phases") or []:
        if not isinstance(phase, dict):
            continue
        phase_title = str(phase.get("title") or phase.get("phase_name") or phase.get("tag") or "Roadmap Phase").strip()
        for task in phase.get("tasks") or []:
            if not isinstance(task, dict):
                continue
            lamp = str(task.get("skillLamp") or task.get("skill_lamp") or task.get("related_skill") or "").strip()
            key = _progress_skill_key(lamp)
            if not key:
                continue
            row = rows.setdefault(key, {"name": lamp, "done": 0, "total": 0, "tasks": []})
            row["total"] = int(row.get("total") or 0) + 1
            task_title = str(task.get("task_title") or task.get("title") or "Roadmap task").strip()
            row["tasks"] = _unique_strings([*row.get("tasks", []), f"{phase_title}: {task_title}"])[:6]
            if task.get("completed") or str(task.get("status") or "").casefold() == "completed":
                row["done"] = int(row.get("done") or 0) + 1

    output: list[Dict[str, Any]] = []
    for row in rows.values():
        total = max(0, int(row.get("total") or 0))
        done = max(0, int(row.get("done") or 0))
        progress_value = round((done / total) * 100) if total else 0
        output.append(
            {
                "name": row["name"],
                "progress": max(0, min(100, progress_value)),
                "status": "Learned" if progress_value >= 100 else "Missing",
                "tasks": row.get("tasks", [])[:6],
            }
        )
    return sorted(output, key=lambda item: (item["status"] == "Learned", item["name"].casefold()))


def _related_skill_pool(digital_twin: Dict[str, Any], roadmap: Dict[str, Any]) -> list[str]:
    return _unique_strings(_roadmap_skill_lamps(roadmap))


def _initial_learned_skill_pool(digital_twin: Dict[str, Any], roadmap: Dict[str, Any]) -> list[str]:
    return _unique_strings([
        *(digital_twin.get("selected_skills") or []),
        *(digital_twin.get("current_skills") or []),
        *(digital_twin.get("soft_skills") or []),
    ])


def _merge_skill_progress_rows(rows: Any, learned_skills: Any, missing_skills: Any) -> list[Dict[str, Any]]:
    by_key: Dict[str, Dict[str, Any]] = {}

    def add_row(name: Any, progress_value: Any, tasks: Any = None) -> None:
        text_value = str(name or "").strip()
        key = _progress_skill_key(text_value)
        if not key:
            return
        try:
            progress_number = int(float(str(progress_value)))
        except (TypeError, ValueError):
            progress_number = 0
        progress_number = max(0, min(100, progress_number))
        task_values = _unique_strings(tasks or [])
        existing = by_key.get(key)
        if not existing:
            by_key[key] = {
                "name": text_value,
                "progress": progress_number,
                "tasks": task_values[:6],
            }
            return
        existing["progress"] = max(int(existing.get("progress") or 0), progress_number)
        existing["tasks"] = _unique_strings([*existing.get("tasks", []), *task_values])[:6]

    for row in rows or []:
        if isinstance(row, dict):
            add_row(row.get("name"), row.get("progress", 0), row.get("tasks") or [])

    for skill in missing_skills or []:
        add_row(skill, 0)
    for skill in learned_skills or []:
        add_row(skill, 100)

    output: list[Dict[str, Any]] = []
    for row in by_key.values():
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


def _sync_learned_and_missing_skills(digital_twin: Dict[str, Any], progress: Dict[str, Any]) -> None:
    roadmap = digital_twin.get("roadmap") if isinstance(digital_twin.get("roadmap"), dict) else {}
    current_skills = _unique_strings([
        *(digital_twin.get("selected_skills") or []),
        *(digital_twin.get("current_skills") or []),
    ])
    skill_progress = _roadmap_task_skill_progress(roadmap)
    learned = _unique_strings(
        row.get("name")
        for row in skill_progress
        if isinstance(row, dict) and int(row.get("progress") or 0) >= 100
    )
    missing = _unique_strings(
        row.get("name")
        for row in skill_progress
        if isinstance(row, dict) and int(row.get("progress") or 0) < 100
    )
    related = _unique_strings(row.get("name") for row in skill_progress if isinstance(row, dict))
    skill_progress = _merge_skill_progress_rows(skill_progress, learned, missing)

    digital_twin["learned_skills"] = learned
    digital_twin["selected_skills"] = current_skills
    digital_twin["current_skills"] = current_skills
    digital_twin["missing_skills"] = missing
    digital_twin["required_skills"] = related
    digital_twin["related_skills"] = related
    digital_twin["skill_progress"] = skill_progress
    progress["skill_progress"] = skill_progress
    progress["learned_skill_keys"] = [_progress_skill_key(skill) for skill in learned]
    progress["learned_skill_count"] = len(learned)
    progress["missing_skill_count"] = len(missing)
    progress["total_skill_count"] = len(related)

    if isinstance(roadmap, dict):
        roadmap["learned_skills"] = learned
        roadmap["missing_skills"] = missing
        roadmap["required_skills"] = related
        roadmap["related_skills"] = related
        roadmap["skill_progress"] = skill_progress
        digital_twin["roadmap"] = roadmap

    _sync_result_section_skill_state(digital_twin, related, learned, missing, skill_progress)
    _sync_avatar_skill_lights(digital_twin, skill_progress)


def _sync_result_section_skill_state(
    digital_twin: Dict[str, Any],
    related: list[str],
    learned: list[str],
    missing: list[str],
    skill_progress: list[Dict[str, Any]],
) -> None:
    result_sections = digital_twin.get("result_sections")
    if not isinstance(result_sections, dict):
        return
    readiness = result_sections.setdefault("skills_readiness", {})
    if not isinstance(readiness, dict):
        return

    total = len(related)
    coverage = round((len(learned) / total) * 100) if total else 0
    missing_keys = {_progress_skill_key(skill) for skill in missing}
    readiness["required_skills"] = related
    readiness["matching_skills"] = learned
    readiness["learned_skills"] = learned
    readiness["missing_skills"] = missing
    readiness["skill_progress"] = skill_progress
    readiness["total_skill_count"] = total
    readiness["skill_coverage_percentage"] = coverage
    readiness["readiness_score"] = coverage
    recommendations = []
    for item in readiness.get("missing_skill_recommendations") or []:
        if not isinstance(item, dict):
            continue
        if _progress_skill_key(item.get("skill")) in missing_keys:
            recommendations.append(item)
    if missing and not recommendations:
        recommendations = [
            {
                "skill": skill,
                "priority_score": 70,
                "reason": "Roadmap skill still has incomplete related tasks.",
            }
            for skill in missing
        ]
    readiness["missing_skill_recommendations"] = recommendations


def _sync_avatar_skill_lights(digital_twin: Dict[str, Any], skill_progress: list[Dict[str, Any]]) -> None:
    lights = [
        {
            "name": row.get("name"),
            "progress": int(row.get("progress") or 0),
            "status": "Learned" if int(row.get("progress") or 0) >= 100 else "Missing",
            "tasks": row.get("tasks") or [],
        }
        for row in skill_progress
        if isinstance(row, dict) and _progress_skill_key(row.get("name"))
    ]
    avatar_data = digital_twin.get("avatar_dashboard_data")
    if isinstance(avatar_data, dict):
        avatar_data["skill_lights"] = lights
    result_sections = digital_twin.get("result_sections")
    if isinstance(result_sections, dict):
        section_avatar = result_sections.get("avatar_dashboard_data")
        if isinstance(section_avatar, dict):
            section_avatar["skill_lights"] = lights


def _phase0_value(input_data: Dict[str, Any], edit_field: str, fallback: Any) -> str:
    if edit_field == "ProgrammingLanguages":
        skills = input_data.get("technical_skills") or []
        if isinstance(skills, list):
            values = [str(skill) for skill in skills if str(skill).strip() and str(skill).strip().lower() != "none"]
            return ", ".join(values) if values else "Not provided"

    for key in PHASE0_FIELD_ALIASES.get(edit_field, ()):
        value = input_data.get(key)
        if value is not None and str(value).strip():
            return str(value)

    return str(fallback) if fallback is not None and str(fallback).strip() else "Not provided"


def _is_blocked_country_value(value: Any) -> bool:
    text = str(value or "").strip().casefold()
    return text in {"israel", "il", "+972"} or text.startswith("+972")


def _sanitize_blocked_country_fields(input_data: Dict[str, Any]) -> Dict[str, Any]:
    sanitized = dict(input_data or {})
    blocked_pairs = [
        ("country", "country_code"),
        ("current_residence", "current_residence_code"),
        ("nationality", "nationality_code"),
    ]
    for value_key, code_key in blocked_pairs:
        if _is_blocked_country_value(sanitized.get(value_key)) or _is_blocked_country_value(sanitized.get(code_key)):
            sanitized[value_key] = None
            sanitized[code_key] = None

    if _is_blocked_country_value(sanitized.get("phone_country_iso")):
        sanitized["phone_country_iso"] = None
        sanitized["phone_country_dial_code"] = None
    if (
        _is_blocked_country_value(sanitized.get("phone_country_dial_code"))
        or _is_blocked_country_value(sanitized.get("phone_number"))
        or _is_blocked_country_value(sanitized.get("phone"))
    ):
        sanitized["phone_country_iso"] = None
        sanitized["phone_country_dial_code"] = None
        sanitized["phone_number"] = None
        sanitized["phone"] = None
    if _is_blocked_country_value(sanitized.get("preferred_location")):
        sanitized["preferred_location"] = None
    return sanitized


def _refresh_phase0_confirmation_items(result_data: Dict[str, Any], input_data: Dict[str, Any]) -> Dict[str, Any]:
    updated = dict(result_data or {})
    digital_twin_source = updated.get("digital_twin")
    digital_twin = dict(digital_twin_source) if isinstance(digital_twin_source, dict) else {}
    roadmap_source = digital_twin.get("roadmap")
    roadmap = dict(roadmap_source) if isinstance(roadmap_source, dict) else {}
    phases = []

    for phase in roadmap.get("phases") or []:
        if not isinstance(phase, dict):
            phases.append(phase)
            continue

        phase_copy = dict(phase)
        if phase_copy.get("id") == "phase0" or phase_copy.get("tag") == "Profile Confirmation":
            refreshed_items = []
            for item in phase_copy.get("confirmation_items") or []:
                if not isinstance(item, dict):
                    refreshed_items.append(item)
                    continue
                item_copy = dict(item)
                edit_field = item_copy.get("edit_field") or item_copy.get("editField") or item_copy.get("field") or ""
                item_copy["value"] = _phase0_value(input_data, str(edit_field), item_copy.get("value"))
                refreshed_items.append(item_copy)
            phase_copy["confirmation_items"] = refreshed_items
        phases.append(phase_copy)

    if phases:
        roadmap["phases"] = phases
        digital_twin["roadmap"] = roadmap
        digital_twin["roadmap_phases"] = phases
        updated["digital_twin"] = digital_twin
        updated["roadmap_phases"] = phases
    updated["input_summary"] = input_data
    return updated


def _valid_phone(value: Any) -> bool:
    phone = str(value or "").strip()
    digits = phone[1:] if phone.startswith("+") else ""
    return bool(digits) and digits.isdigit() and 7 <= len(digits) <= 15 and digits[0] != "0"


def _contains_blocked_country(payload: Dict[str, Any]) -> bool:
    blocked_keys = {
        "country",
        "country_code",
        "current_residence",
        "current_residence_code",
        "nationality",
        "nationality_code",
        "phone_country_iso",
        "phone_country_dial_code",
        "phone_number",
        "phone",
        "preferred_location",
    }
    return any(_is_blocked_country_value(payload.get(key)) for key in blocked_keys)


def _normalize_career_role_display(input_data: Dict[str, Any], digital_twin: Dict[str, Any]) -> tuple[Dict[str, Any], Dict[str, Any]]:
    input_copy = dict(input_data or {})
    twin_copy = dict(digital_twin or {})
    roadmap = dict(twin_copy.get("roadmap") or {}) if isinstance(twin_copy.get("roadmap"), dict) else {}
    raw_career = (
        input_copy.get("desired_career_path")
        or input_copy.get("preferred_track")
        or roadmap.get("career_path")
        or twin_copy.get("best_track")
        or twin_copy.get("target_track")
    )
    role_candidates = (
        input_copy.get("preferred_job_roles")
        or twin_copy.get("preferred_job_roles")
        or [input_copy.get("desired_job_role") or twin_copy.get("desired_job_role") or roadmap.get("preferred_job_role")]
    )
    role_parent = next((role_parent_career(role) for role in role_candidates if role_parent_career(role)), "")
    career = role_parent if role_parent and not is_official_career(raw_career) else normalize_career(raw_career)
    roles = normalize_roles(role_candidates, career)
    role = roles[0] if roles else ""

    input_copy["desired_career_path"] = career
    input_copy["preferred_track"] = career
    input_copy["preferred_job_roles"] = roles
    input_copy["desired_job_role"] = role
    input_copy["dream_job"] = role

    for key in ("desired_career_path", "preferred_track", "best_track", "target_track"):
        twin_copy[key] = career
    twin_copy["preferred_job_roles"] = roles
    twin_copy["preferred_job_role"] = role
    twin_copy["desired_job_role"] = role

    if roadmap:
        roadmap["desired_career_path"] = career
        roadmap["career_path"] = career
        roadmap["preferred_job_role"] = role
        twin_copy["roadmap"] = roadmap
        twin_copy["roadmap_phases"] = roadmap.get("phases", twin_copy.get("roadmap_phases", []))

    result_sections = twin_copy.get("result_sections")
    if isinstance(result_sections, dict):
        for section_key in ("skills_readiness", "career_matches"):
            section = result_sections.get(section_key)
            if isinstance(section, dict):
                section["target_track"] = career

    return input_copy, twin_copy


def _profile_response(result_row: StudentResult, input_row: StudentInput | None, student_id: str) -> Dict[str, Any]:
    result_data = result_row.result_data or {}
    input_data = _sanitize_blocked_country_fields(input_row.input_data if input_row else {})
    result_data = _refresh_phase0_confirmation_items(dict(result_data or {}), input_data)
    digital_twin = result_data.get("digital_twin", {})
    if not isinstance(digital_twin, dict):
        digital_twin = {}
    input_data, digital_twin = _normalize_career_role_display(input_data, digital_twin)
    result_data["digital_twin"] = digital_twin
    result_data = _refresh_phase0_confirmation_items(dict(result_data or {}), input_data)
    digital_twin = result_data.get("digital_twin", digital_twin)
    result_sections = digital_twin.get("result_sections", {}) if isinstance(digital_twin, dict) else {}
    digital_twin, result_sections = repair_digital_twin_links(dict(digital_twin), result_sections)
    progress = result_data.get("progress")
    if not isinstance(progress, dict):
        progress = digital_twin.get("roadmap_progress") if isinstance(digital_twin, dict) else None
    if not isinstance(progress, dict):
        progress = _empty_progress()
    normalized_result = _attach_progress({"digital_twin": digital_twin, "progress": progress}, progress)
    digital_twin = normalized_result["digital_twin"]
    progress = normalized_result["progress"]
    result_sections = digital_twin.get("result_sections", {}) if isinstance(digital_twin, dict) else {}
    return {
        "student_id": student_id,
        "result_id": result_row.id,
        "input_id": input_row.id if input_row else None,
        "created_at": result_row.created_at.isoformat(),
        "updated_at": result_row.updated_at.isoformat() if result_row.updated_at else result_row.created_at.isoformat(),
        "digital_twin": digital_twin,
        "result_sections": result_sections,
        "input_summary": input_data,
        "progress": progress,
        "overall_progress": progress.get("overall_progress", 0),
        "pdf_url": result_row.pdf_url,
        "pdf_path": result_row.pdf_path,
    }


@app.post("/create_digital_twin", summary="Create or update the current user's digital twin")
def create_digital_twin(
    form: StudentForm,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    try:
        existing_result = _latest_result_for_user(db, current_user.id)
        existing_student_id = _student_id_from_result(existing_result)
        existing_input = (
            _current_input_for_user(db, current_user.id, existing_student_id)
            if existing_student_id
            else _current_input_for_user(db, current_user.id)
        )
        existing_input_data = existing_input.input_data if existing_input and isinstance(existing_input.input_data, dict) else {}
        unfinished_student_id = str(existing_input_data.get("student_id") or "").strip()
        student_id = existing_student_id or unfinished_student_id or next_student_id()

        student_payload = normalize_student_payload(form.model_dump())
        student_payload["student_id"] = student_id
        existing_meshy_avatar = existing_input_data.get("meshy_avatar")
        if not isinstance(existing_meshy_avatar, dict):
            existing_avatar_payload = existing_input_data.get("avatar_payload")
            if isinstance(existing_avatar_payload, dict):
                existing_meshy_avatar = existing_avatar_payload.get("meshy_avatar")

        def attach_meshy_avatar(avatar: Dict[str, Any]) -> None:
            student_payload["meshy_avatar"] = avatar
            for avatar_key in ("avatar_payload", "avatar_data"):
                avatar_value = student_payload.get(avatar_key)
                if isinstance(avatar_value, dict):
                    avatar_value = dict(avatar_value)
                else:
                    avatar_value = {}
                avatar_value["meshy_avatar"] = avatar
                avatar_value["appearance"] = student_payload.get("appearance") or avatar_value.get("appearance") or {}
                student_payload[avatar_key] = avatar_value

        student_input = existing_input
        if student_input:
            student_input.input_data = student_payload
            student_input.updated_at = datetime.utcnow()
        else:
            student_input = StudentInput(user_id=current_user.id, input_data=student_payload)
            db.add(student_input)
        db.commit()
        db.refresh(student_input)

        def persist_meshy_avatar(avatar: Dict[str, Any]) -> None:
            attach_meshy_avatar(avatar)
            student_input.input_data = dict(student_payload)
            student_input.updated_at = datetime.utcnow()
            db.add(student_input)
            db.commit()
            db.refresh(student_input)

        meshy_avatar = build_meshy_avatar(student_payload, existing_meshy_avatar, on_update=persist_meshy_avatar)
        attach_meshy_avatar(meshy_avatar)
        student_input.input_data = student_payload
        student_input.updated_at = datetime.utcnow()
        db.add(student_input)
        db.commit()
        db.refresh(student_input)

        digital_twin = run_student_pipeline(student_payload)
        progress = _empty_progress()
        progress["student_id"] = student_id
        progress["total_count"] = int((digital_twin.get("roadmap") or {}).get("total_tasks") or progress.get("total_count") or 0)
        synced = _attach_progress({"digital_twin": digital_twin, "progress": progress}, progress)
        digital_twin = synced["digital_twin"]
        progress = synced["progress"]

        save_student_json(student_id, student_payload)
        upsert_student_csv(student_id, student_payload)

        student_input.input_data = student_payload
        student_input.updated_at = datetime.utcnow()
        db.add(student_input)
        db.flush()

        pdf_path = generate_student_pdf(student_id, {
            "input_summary": student_payload,
            "digital_twin": digital_twin,
            "progress": progress,
        })
        pdf_url = os.path.join("/pdf_reports", os.path.basename(pdf_path)).replace("\\", "/")

        result = {
            "student_id": student_id,
            "input_id": student_input.id,
            "digital_twin": digital_twin,
            "progress": progress,
            "overall_progress": progress.get("overall_progress", 0),
            "pdf_path": pdf_path,
            "pdf_url": pdf_url,
            "dashboard_url": f"{os.environ.get('DASHBOARD_BASE','http://localhost:8501')}/Results?student={student_id}"
        }
        if existing_result:
            student_result = existing_result
            student_result.result_data = result
            student_result.pdf_path = pdf_path
            student_result.pdf_url = pdf_url
            student_result.updated_at = datetime.utcnow()
        else:
            student_result = StudentResult(
                user_id=current_user.id,
                result_data=result,
                pdf_path=pdf_path,
                pdf_url=pdf_url,
            )
            db.add(student_result)
        db.commit()
        db.refresh(student_result)
        result["result_id"] = student_result.id
        return result

    except Exception as e:
        db.rollback()
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Pipeline failed: {str(e)}")

@app.get("/digital_twin/current", summary="Get the current user's saved digital twin")
def get_current_digital_twin(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    result_row = _latest_result_for_user(db, current_user.id)
    student_id = _student_id_from_result(result_row)
    if not result_row or not student_id:
        raise HTTPException(status_code=404, detail="Digital Twin not found")

    input_row = _current_input_for_user(db, current_user.id, student_id)
    return _profile_response(result_row, input_row, student_id)


@app.patch("/digital_twin/progress", summary="Update the current user's roadmap progress")
def update_digital_twin_progress(
    payload: RoadmapProgressUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    result_row = _latest_result_for_user(db, current_user.id)
    student_id = _student_id_from_result(result_row)
    if not result_row or not student_id:
        raise HTTPException(status_code=404, detail="Digital Twin not found")
    if payload.student_id and payload.student_id != student_id:
        raise HTTPException(status_code=404, detail="Digital Twin not found")

    progress = _normalize_progress_payload(payload)
    progress["student_id"] = student_id
    result_row.result_data = _attach_progress(result_row.result_data or {}, progress)
    result_row.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(result_row)

    input_row = _current_input_for_user(db, current_user.id, student_id)
    return _profile_response(result_row, input_row, student_id)


@app.patch("/digital_twin/personal", summary="Update safe personal display fields only")
def update_digital_twin_personal(
    payload: Dict[str, Any],
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    result_row = _latest_result_for_user(db, current_user.id)
    student_id = _student_id_from_result(result_row)
    if not result_row or not student_id:
        raise HTTPException(status_code=404, detail="Digital Twin not found")

    input_row = _current_input_for_user(db, current_user.id, student_id)
    if not input_row:
        raise HTTPException(status_code=404, detail="Digital Twin not found")

    input_data = dict(input_row.input_data or {})
    existing_meshy_avatar = input_data.get("meshy_avatar")
    if not isinstance(existing_meshy_avatar, dict):
        existing_avatar_payload = input_data.get("avatar_payload")
        if isinstance(existing_avatar_payload, dict):
            existing_meshy_avatar = existing_avatar_payload.get("meshy_avatar")

    safe_payload = {key: value for key, value in payload.items() if key in SAFE_PERSONAL_FIELDS}
    if isinstance(existing_meshy_avatar, dict):
        safe_payload.setdefault("meshy_avatar", existing_meshy_avatar)
        for avatar_key in ("avatar_payload", "avatar_data"):
            avatar_payload = safe_payload.get(avatar_key)
            if isinstance(avatar_payload, dict):
                avatar_payload = dict(avatar_payload)
                avatar_payload.setdefault("meshy_avatar", existing_meshy_avatar)
                avatar_payload.setdefault("appearance", safe_payload.get("appearance") or input_data.get("appearance") or {})
                safe_payload[avatar_key] = avatar_payload
    if "phone_number" in safe_payload and not _valid_phone(safe_payload.get("phone_number")):
        raise HTTPException(status_code=422, detail="Enter a valid phone number with country code")
    if _contains_blocked_country(safe_payload):
        raise HTTPException(status_code=422, detail="Select another country or location")
    input_data.update(safe_payload)
    input_row.input_data = input_data
    input_row.updated_at = datetime.utcnow()

    result_data = _refresh_phase0_confirmation_items(dict(result_row.result_data or {}), input_data)
    result_row.result_data = result_data
    result_row.updated_at = datetime.utcnow()
    save_student_json(student_id, input_data)
    upsert_student_csv(student_id, input_data)
    db.commit()
    db.refresh(result_row)
    return _profile_response(result_row, input_row, student_id)


@app.delete("/digital_twin/account", summary="Delete current user account and Digital Twin data")
def delete_digital_twin_account(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, str]:
    email = (current_user.email or "").strip().lower()
    user_filter = (User.id == current_user.id) | (User.email == email)
    if current_user.google_sub:
        user_filter = user_filter | (User.google_sub == current_user.google_sub)
    users = db.query(User).filter(user_filter).all()
    user_ids = [user.id for user in users]
    if not user_ids:
        user_ids = [current_user.id]

    input_rows = db.query(StudentInput).filter(StudentInput.user_id.in_(user_ids)).all()
    if email:
        email_input_rows = db.query(StudentInput).filter(StudentInput.input_data["email"].astext == email).all()
        for row in email_input_rows:
            if row.user_id not in user_ids:
                user_ids.append(row.user_id)
            if row not in input_rows:
                input_rows.append(row)
    result_rows = db.query(StudentResult).filter(StudentResult.user_id.in_(user_ids)).all()
    student_ids = {
        sid for sid in
        [_student_id_from_result(row) for row in result_rows]
        if sid
    }
    for row in input_rows:
        data = row.input_data if isinstance(row.input_data, dict) else {}
        if data.get("student_id"):
            student_ids.add(str(data["student_id"]))

    for row in result_rows:
        for path in (row.pdf_path, os.path.join(PDF_DIR, f"{_student_id_from_result(row)}_report.pdf")):
            if path and os.path.exists(path):
                try:
                    os.remove(path)
                except OSError:
                    pass

    for student_id in student_ids:
        for folder in ("./reports/roadmaps", "./charts_temp"):
            if os.path.isdir(folder):
                for name in os.listdir(folder):
                    if name.startswith(student_id):
                        try:
                            os.remove(os.path.join(folder, name))
                        except OSError:
                            pass

    delete_meshy_avatar_storage(student_ids)
    delete_student_storage(student_ids, [email])
    db.query(StudentResult).filter(StudentResult.user_id.in_(user_ids)).delete(synchronize_session=False)
    db.query(StudentInput).filter(StudentInput.user_id.in_(user_ids)).delete(synchronize_session=False)
    db.query(PasswordResetToken).filter(PasswordResetToken.user_id.in_(user_ids)).delete(synchronize_session=False)
    db.query(EmailVerificationCode).filter(EmailVerificationCode.user_id.in_(user_ids)).delete(synchronize_session=False)
    db.query(User).filter(User.id.in_(user_ids)).delete(synchronize_session=False)
    db.commit()
    return {"status": "deleted", "message": "Account and all Digital Twin records were deleted."}


@app.get("/get_digital_twin/{student_id}", summary="Get student digital twin")
def get_digital_twin(
    student_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """
    Retrieve an existing digital twin by Student ID.
    """
    result_row = _latest_result_for_user(db, current_user.id)
    current_student_id = _student_id_from_result(result_row)
    input_row = _input_for_student(db, current_user.id, student_id)
    if not result_row or not input_row:
        raise HTTPException(status_code=404, detail="Student not found")
    if current_student_id != student_id:
        raise HTTPException(status_code=404, detail="Student not found")

    return _profile_response(result_row, input_row, student_id)


PDF_DIR = os.environ.get("PDF_OUTPUT_DIR", "./reports/pdf_reports")
if not os.path.exists(PDF_DIR):
    os.makedirs(PDF_DIR)


@app.get("/pdf_reports/{filename}", summary="Get a generated PDF report")
def get_pdf_report(
    filename: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    safe_name = os.path.basename(filename)
    pdf_path = os.path.join(PDF_DIR, safe_name)
    owned = (
        db.query(StudentResult)
        .filter(StudentResult.user_id == current_user.id)
        .filter(StudentResult.pdf_url == f"/pdf_reports/{safe_name}")
        .first()
    )
    if not owned:
        raise HTTPException(status_code=404, detail="PDF not found")
    if not os.path.exists(pdf_path):
        input_row = _current_input_for_user(db, current_user.id, _student_id_from_result(owned))
        profile = _profile_response(owned, input_row, _student_id_from_result(owned) or safe_name.replace("_report.pdf", ""))
        pdf_path = generate_student_pdf(profile["student_id"], profile)
        owned.pdf_path = pdf_path
        owned.pdf_url = os.path.join("/pdf_reports", os.path.basename(pdf_path)).replace("\\", "/")
        db.commit()
    return FileResponse(pdf_path, media_type="application/pdf", filename=safe_name)


@app.get("/digital_twin/pdf", summary="Generate and download current user's PDF report")
def get_current_pdf_report(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    result_row = _latest_result_for_user(db, current_user.id)
    student_id = _student_id_from_result(result_row)
    if not result_row or not student_id:
        raise HTTPException(status_code=404, detail="Digital Twin not found")
    input_row = _current_input_for_user(db, current_user.id, student_id)
    profile = _profile_response(result_row, input_row, student_id)
    pdf_path = generate_student_pdf(student_id, profile)
    result_row.pdf_path = pdf_path
    result_row.pdf_url = os.path.join("/pdf_reports", os.path.basename(pdf_path)).replace("\\", "/")
    result_row.updated_at = datetime.utcnow()
    db.commit()
    return FileResponse(pdf_path, media_type="application/pdf", filename=os.path.basename(pdf_path))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

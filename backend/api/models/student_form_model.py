from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator
from typing import Any, Dict, List, Optional

from backend.api.utils.career_role_normalizer import DEFAULT_CAREER, normalize_career, normalize_roles

class StudentForm(BaseModel):
    # Personal Information
    full_name: str = Field(..., min_length=1)
    student_id: Optional[str] = None
    email: EmailStr
    phone: Optional[str] = None
    phone_number: Optional[str] = None
    date_of_birth: Optional[str] = None
    place_of_birth: Optional[str] = None
    current_residence: Optional[str] = None
    current_residence_code: Optional[str] = None
    nationality: Optional[str] = None
    nationality_code: Optional[str] = None
    address: Optional[str] = None
    city_governorate: Optional[str] = None
    country: Optional[str] = None
    country_code: Optional[str] = None
    phone_country_iso: Optional[str] = None
    phone_country_dial_code: Optional[str] = None
    age: Optional[int] = None
    university: Optional[str] = "October 6th University"
    department: str = Field(..., min_length=1)
    academic_year: Optional[str] = None
    academic_level: str = Field(..., min_length=1)
    gpa: float = Field(..., ge=0.0, le=4.0)
    graduation_year: Optional[int] = None

    # Academic Profile
    completed_courses: List[str] = Field(default_factory=list)
    completed_grades: List[str] = Field(default_factory=list)
    major_course_grades: Dict[str, str] = Field(default_factory=dict)
    major_course_grade_summary: Optional[str] = None
    current_courses: List[str] = Field(default_factory=list)
    core_subjects_taken: List[str] = Field(default_factory=list)
    core_subjects_missing: List[str] = Field(default_factory=list)
    favorite_subjects: List[str] = Field(default_factory=list)
    attendance_level: Optional[str] = None
    electives_taken: List[str] = Field(default_factory=list)
    academic_weaknesses: Optional[str] = None

    # Avatar & physical profile
    student_photo: Dict[str, Any] = Field(default_factory=dict)
    avatar_payload: Dict[str, Any] = Field(default_factory=dict)
    avatar_data: Dict[str, Any] = Field(default_factory=dict)
    appearance: Dict[str, Any] = Field(default_factory=dict)
    gender: Optional[str] = None
    height_cm: Optional[float] = None
    height_meters: Optional[float] = None
    weight_kg: Optional[float] = None
    hair_style: Optional[str] = None
    hair_color: Optional[str] = None
    eye_color: Optional[str] = None
    skin_tone: Optional[str] = None

    # Skills
    technical_skills: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)
    languages: List[str] = Field(..., min_length=1)
    language_levels: List[str] = Field(default_factory=list)
    language_level_map: Dict[str, str] = Field(default_factory=dict)
    certifications: List[str] = Field(default_factory=list)

    # Career Preferences
    desired_career_path: str = Field(..., min_length=1)
    preferred_track: str = DEFAULT_CAREER
    desired_job_role: str = "Developer"
    preferred_job_roles: List[str] = Field(default_factory=list)
    target_company: Optional[str] = None
    preferred_location: Optional[str] = None
    preferred_country: Optional[str] = None
    preferred_work_type: Optional[str] = None
    preferred_company_type: Optional[str] = None
    work_type: str = "Hybrid"

    # Experiences
    external_courses: List[str] = Field(default_factory=list)
    preferred_learning_platforms: List[str] = Field(default_factory=list)
    internships: List[str] = Field(default_factory=list)
    internship_experience: Optional[str] = None
    hackathons: List[str] = Field(default_factory=list)
    clubs: List[str] = Field(default_factory=list)
    volunteer_work: List[str] = Field(default_factory=list)
    volunteering: Optional[str] = None
    work_experience_level: Optional[str] = None
    projects: List[str] = Field(default_factory=list)
    github_link: Optional[str] = None

    # Personality & Interests
    enjoy_tasks: Optional[str] = None
    hate_tasks: Optional[str] = None
    introvert_or_extrovert: Optional[str] = None
    teamwork_or_solo: Optional[str] = None
    enjoy_logic: Optional[bool] = None
    enjoy_creativity: Optional[bool] = None
    dream_job: Optional[str] = None
    interests: List[str] = Field(default_factory=list)
    interests_and_hobbies: List[str] = Field(default_factory=list)
    favourite_tech: List[str] = Field(default_factory=list)
    industries_loved: List[str] = Field(default_factory=list)
    hobbies: List[str] = Field(default_factory=list)
    problem_solving_preference: Optional[str] = None
    creativity_level: Optional[str] = None

    # Learning style
    learning_style: Optional[str] = None
    learning_speed: Optional[str] = None
    daily_hours: Optional[int] = None
    weekly_days: Optional[int] = None
    daily_learning_hours: Optional[int] = None

    # Motivation
    goal_6_months: Optional[str] = None
    goal_2_years: Optional[str] = None
    why_this_career: Optional[str] = None
    biggest_challenge: Optional[str] = None
    grad_year: int = Field(..., ge=2026, le=2100)

    @model_validator(mode="before")
    @classmethod
    def normalize_legacy_mvc_payload(cls, data):
        if not isinstance(data, dict):
            return data

        normalized = dict(data)
        major_grades = normalized.get("major_course_grades")
        if isinstance(major_grades, str):
            summary = major_grades.strip()
            normalized["major_course_grades"] = {}
            if summary and not normalized.get("major_course_grade_summary"):
                normalized["major_course_grade_summary"] = summary

        if normalized.get("graduation_year") and not normalized.get("grad_year"):
            normalized["grad_year"] = normalized["graduation_year"]

        if normalized.get("height_cm") and not normalized.get("height_meters"):
            try:
                normalized["height_meters"] = float(normalized["height_cm"]) / 100
            except (TypeError, ValueError):
                pass

        desired_path = normalize_career(normalized.get("desired_career_path") or DEFAULT_CAREER)
        normalized["desired_career_path"] = desired_path
        normalized["preferred_track"] = desired_path
        role_candidates = normalized.get("preferred_job_roles") or [
            normalized.get("desired_job_role") or normalized.get("dream_job")
        ]
        normalized["preferred_job_roles"] = normalize_roles(role_candidates, desired_path)
        if normalized["preferred_job_roles"]:
            normalized["desired_job_role"] = normalized["preferred_job_roles"][0]
        string_defaults = {
            "preferred_track": desired_path,
            "desired_job_role": normalized["preferred_job_roles"][0] if normalized["preferred_job_roles"] else desired_path,
            "work_type": "Hybrid",
        }
        for field_name, fallback in string_defaults.items():
            if normalized.get(field_name) is None:
                normalized[field_name] = fallback

        return normalized

    @field_validator("full_name", "department", "academic_level", "desired_career_path")
    @classmethod
    def non_blank_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("field is required")
        return value

    @model_validator(mode="after")
    def validate_final_form_rules(self):
        phone = (self.phone_number or self.phone or "").strip()
        if not phone.startswith("+") or not phone[1:].isdigit() or not (7 <= len(phone[1:]) <= 15):
            raise ValueError("phone number must include a valid country code and digits")

        if any(language.strip().casefold() == "none" for language in self.languages):
            raise ValueError("languages cannot include None")

        missing_levels = [
            language for language in self.languages
            if language.strip() and not self.language_level_map.get(language)
        ]
        if missing_levels:
            raise ValueError("every selected language must have a level")

        if self.height_cm is not None and self.height_cm <= 0:
            raise ValueError("height_cm must be greater than 0")

        blocked_country_values = {
            self.country,
            self.country_code,
            self.current_residence,
            self.current_residence_code,
            self.nationality,
            self.nationality_code,
            self.phone_country_iso,
            self.phone_country_dial_code,
            self.phone_number,
            self.phone,
            self.preferred_location,
        }
        if any(
            str(value or "").strip().casefold() in {"israel", "il", "+972"}
            or str(value or "").strip().startswith("+972")
            for value in blocked_country_values
        ):
            raise ValueError("select another country or location")

        return self

import streamlit as st
import requests
import json
import pandas as pd
from datetime import datetime
import os
import re
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
sys.path.append(str(Path(__file__).resolve().parents[3]))
from auth_client import API_BASE_URL, auth_headers, render_user_sidebar, require_auth
from theme import apply_theme
from backend.rules.role_skills import technical_skill_options

# Page config
st.set_page_config(page_title="Create Digital Twin", page_icon="DT", layout="wide")
apply_theme(default_theme="light")

def sanitize_and_split(raw: str):
    if raw is None:
        return []
    # normalize various comma-like chars and multiple whitespace / zero-width chars
    # Replace non-ASCII comma variants with ASCII comma
    raw = raw.replace('\u060C', ',')  # Arabic comma
    raw = re.sub(r'[\u200B\u200C\uFEFF]', '', raw)  # remove zero-width chars / BOM
    # Replace all whitespace sequences with a single space (but keep commas as separators)
    raw = re.sub(r'\s+', ' ', raw).strip()
    # Replace any semicolons with commas (common paste issue)
    raw = raw.replace(';', ',')
    # Collapse repeated commas (so empty items go away)
    raw = re.sub(r',\s*,+', ',', raw)
    # Split on commas, strip each item and remove empty strings
    items = [s.strip() for s in raw.split(',') if s and s.strip()]
    return items

CAREER_PATHS = [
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

DEFAULT_OPTIONS = {
    "departments": ["Computer Science", "Artificial Intelligence", "Network", "Information System"],
    "academic_levels": ["Freshman", "Sophomore", "Junior", "Senior"],
    "career_tracks": CAREER_PATHS,
    "career_paths": CAREER_PATHS,
    "preferred_tracks": CAREER_PATHS,
    "technical_skills": technical_skill_options(),
    "soft_skills": ["Communication", "Teamwork", "Leadership", "Problem Solving", "Time Management", "Critical Thinking"],
    "languages": ["Arabic", "English", "French", "German"],
    "certifications": ["AWS Cloud Practitioner", "Cisco CCNA", "Google Data Analytics", "Azure Fundamentals"],
    "course_titles": ["Data Structures", "Database Systems", "Operating Systems", "Machine Learning"],
    "job_roles": [role for roles in PREFERRED_JOB_ROLES_BY_CAREER_PATH.values() for role in roles],
    "preferred_job_roles_by_career_path": PREFERRED_JOB_ROLES_BY_CAREER_PATH,
    "companies": ["Google", "Microsoft", "Amazon", "Vodafone", "Orange"],
    "countries": ["Egypt"],
    "locations": ["Alexandria", "Aswan", "Cairo", "Giza", "Hurghada", "Mansoura", "Remote", "Smart Village", "Suez", "Tanta"],
    "work_types": ["Remote", "Hybrid", "Onsite"],
    "industries": ["FinTech", "HealthTech", "Education", "E-commerce", "Gaming", "Telecom", "AI Products"],
    "hobbies": ["Coding", "Chess", "Reading", "Gaming", "Design", "Robotics", "Teaching"],
    "enjoy_tasks": ["Analyzing datasets", "Building APIs", "Building dashboards", "Building web interfaces", "Debugging code", "Solving algorithms", "Writing backend code"],
    "dislike_tasks": ["Ambiguous requirements", "Long unstructured meetings", "Manual data entry", "Pure documentation work", "Repetitive testing", "Writing long reports"],
    "project_types": ["Web Application", "Mobile Application", "AI / ML Model", "Data Analysis Dashboard", "Cloud Deployment"],
    "internship_roles": ["Software Engineering Intern", "Frontend Intern", "Backend Intern", "Data Analyst Intern", "Cybersecurity Intern"],
    "volunteer_activities": ["IEEE Student Branch", "Google Developer Student Club", "ACM / ICPC Team", "Peer Mentor"],
    "learning_styles": ["Visual", "Auditory", "Reading/Writing", "Kinesthetic", "Project-based"],
    "learning_speeds": ["Fast", "Moderate", "Slow & Steady"],
    "goal_6_months": [goal for goals in GOAL_6_MONTHS_BY_CAREER_PATH.values() for goal in goals],
    "goal_2_years": [goal for goals in GOAL_2_YEARS_BY_CAREER_PATH.values() for goal in goals],
    "goal_6_months_by_career_path": GOAL_6_MONTHS_BY_CAREER_PATH,
    "goal_2_years_by_career_path": GOAL_2_YEARS_BY_CAREER_PATH,
    "why_this_career": ["It matches my strongest technical skills", "It offers strong job opportunities in Egypt", "It fits my interest in building software products"],
    "challenges": ["Time management", "Weak fundamentals", "Lack of projects", "Low confidence", "English communication", "Finding internships"],
}

@st.cache_data(ttl=300)
def load_input_options():
    try:
        response = requests.get(f"{API_BASE_URL}/input_options", timeout=3)
        if response.status_code == 200:
            data = response.json()
            return {**DEFAULT_OPTIONS, **data}
    except Exception:
        pass
    return DEFAULT_OPTIONS

def option_index(options, value, default=0):
    return options.index(value) if value in options else default

OPTIONS = load_input_options()
user = require_auth()
render_user_sidebar()


def load_current_twin():
    try:
        response = requests.get(f"{API_BASE_URL}/digital_twin/current", headers=auth_headers(), timeout=12)
        if response.status_code == 200:
            return response.json()
        if response.status_code == 404:
            return None
    except requests.RequestException:
        return None
    return None


current_twin = load_current_twin()
if current_twin:
    st.session_state["student_id"] = current_twin.get("student_id")
    st.switch_page("pages/2_Results.py")

# Initialize session state
if 'step' not in st.session_state:
    st.session_state.step = 1

if 'form_data' not in st.session_state:
    st.session_state.form_data = {
        # Personal
        "full_name": "",
        "email": "",
        "phone": "",
        "date_of_birth": "",
        "place_of_birth": "",
        "current_residence": "",
        "nationality": "",
        "address": "",
        "city_governorate": "",
        "country": "Egypt",
        "university": "October 6th University",
        "department": "Computer Science",
        "academic_level": "Freshman",
        "gpa": 0.0,
        
        # Academic
        "completed_courses": [],
        "completed_grades": [],
        "current_courses": [],
        "core_subjects_taken": [],
        "core_subjects_missing": [],
        "electives_taken": [],
        "academic_weaknesses": "",
        
        # Skills
        "technical_skills": [],
        "soft_skills": [],
        "languages": [],
        "certifications": [],
        
        # Career
        "desired_career_path": "Data Science",
        "preferred_track": "Data Science",
        "desired_job_role": "",
        "preferred_job_roles": [],
        "target_company": "",
        "preferred_location": "",
        "preferred_country": "",
        "work_type": "Hybrid",
        
        # Experience
        "external_courses": [],
        "internships": [],
        "hackathons": [],
        "clubs": [],
        "volunteer_work": [],
        "projects": [],
        "github_link": "",
        
        # Personality
        "enjoy_tasks": "",
        "hate_tasks": "",
        "introvert_or_extrovert": "introvert",
        "teamwork_or_solo": "teamwork",
        "enjoy_logic": False,
        "enjoy_creativity": False,
        "dream_job": "",
        "interests": [],
        "favourite_tech": [],
        "industries_loved": [],
        "hobbies": [],
        
        # Learning Style
        "learning_style": "Visual",
        "learning_speed": "Moderate",
        "daily_hours": 2,
        "weekly_days": 5,
        
        # Motivation
        "goal_6_months": "",
        "goal_2_years": "",
        "why_this_career": "",
        "biggest_challenge": "",
        "grad_year": datetime.now().year + 4
    }

if user:
    st.session_state.form_data["full_name"] = user.get("full_name") or user.get("email") or ""
    st.session_state.form_data["email"] = user.get("email") or ""

def next_step():
    st.session_state.step += 1

def prev_step():
    st.session_state.step -= 1

def required_profile_errors(data):
    errors = []
    if not str(data.get("full_name", "")).strip():
        errors.append("Full Name is required.")
    if not str(data.get("email", "")).strip():
        errors.append("Email Address is required.")
    for label, key in [
        ("Date of Birth", "date_of_birth"),
        ("Place of Birth", "place_of_birth"),
        ("Current Residence", "current_residence"),
        ("Nationality", "nationality"),
        ("Phone Number", "phone"),
        ("Address", "address"),
        ("City / Governorate", "city_governorate"),
        ("Country", "country"),
        ("University", "university"),
    ]:
        if not str(data.get(key, "")).strip():
            errors.append(f"{label} is required.")
    if not str(data.get("department", "")).strip():
        errors.append("Department is required.")
    if not str(data.get("academic_level", "")).strip():
        errors.append("Academic Level is required.")
    if data.get("gpa") is None or not (0 <= float(data.get("gpa", 0)) <= 4):
        errors.append("GPA must be between 0 and 4.")
    for label, key in [
        ("Current Residence", "current_residence"),
        ("Nationality", "nationality"),
        ("Country", "country"),
        ("Preferred Location", "preferred_location"),
        ("Preferred Country", "preferred_country"),
    ]:
        text = str(data.get(key, "")).strip().casefold()
        if text in {"israel", "il", "+972"} or text.startswith("+972"):
            errors.append(f"{label} is not available. Select another option.")
    if not data.get("languages"):
        errors.append("Select at least one language.")
    if not str(data.get("desired_career_path", "")).strip():
        errors.append("Career Goal is required.")
    if not data.get("grad_year"):
        errors.append("Expected Graduation Year is required.")
    return errors

# Header
st.title("Create Your Digital Twin")
st.markdown("---")

# Progress Bar
progress = (st.session_state.step - 1) / 7
st.progress(progress)

# Step 1: Personal Information
if st.session_state.step == 1:
    st.header("Step 1: Personal Information")
    
    col1, col2 = st.columns(2)
    with col1:
        st.text_input("Full Name *", st.session_state.form_data["full_name"], disabled=True)
        st.text_input("Email Address *", st.session_state.form_data["email"], disabled=True)
        dob_value = st.date_input("Date of Birth *", value=None)
        st.session_state.form_data["date_of_birth"] = dob_value.isoformat() if dob_value else ""
        st.session_state.form_data["place_of_birth"] = st.text_input("Place of Birth *", st.session_state.form_data["place_of_birth"])
        st.session_state.form_data["phone"] = st.text_input("Phone Number *", st.session_state.form_data["phone"])
    
    with col2:
        st.session_state.form_data["current_residence"] = st.text_input("Current Residence *", st.session_state.form_data["current_residence"])
        st.session_state.form_data["nationality"] = st.text_input("Nationality *", st.session_state.form_data["nationality"])
        st.session_state.form_data["address"] = st.text_input("Address *", st.session_state.form_data["address"])
        st.session_state.form_data["city_governorate"] = st.text_input("City / Governorate *", st.session_state.form_data["city_governorate"])
        st.session_state.form_data["country"] = st.text_input("Country *", st.session_state.form_data["country"])
        st.text_input("University", "October 6th University", disabled=True)
        st.session_state.form_data["university"] = "October 6th University"
        st.session_state.form_data["department"] = st.selectbox(
            "Department *", 
            OPTIONS["departments"],
            index=option_index(OPTIONS["departments"], st.session_state.form_data["department"])
        )
        st.session_state.form_data["academic_level"] = st.selectbox(
            "Academic Level *",
            OPTIONS["academic_levels"],
            index=option_index(OPTIONS["academic_levels"], st.session_state.form_data["academic_level"])
        )
        st.session_state.form_data["gpa"] = st.number_input("GPA (0.0 - 4.0) *", 0.0, 4.0, float(st.session_state.form_data["gpa"]))

    if st.button("Next ➡️"):
        step_errors = [
            error for error in required_profile_errors(st.session_state.form_data)
            if error.startswith(("Full Name", "Email Address", "Date of Birth", "Place of Birth", "Current Residence", "Nationality", "Phone Number", "Address", "City / Governorate", "Country", "University", "Department", "Academic Level", "GPA"))
        ]
        if step_errors:
            for error in step_errors:
                st.error(error)
        else:
            next_step()
            st.rerun()

# Step 2: Academic Profile
elif st.session_state.step == 2:
    st.header("Step 2: Academic Profile")
    
    st.session_state.form_data["completed_courses"] = st.multiselect(
        "Completed Courses",
        OPTIONS["course_titles"],
        default=[c for c in st.session_state.form_data["completed_courses"] if c in OPTIONS["course_titles"]],
    )
    grade_options = ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D", "F"]
    grades = []
    if st.session_state.form_data["completed_courses"]:
        st.caption("Select one grade for each completed course.")
        for course in st.session_state.form_data["completed_courses"]:
            previous = st.session_state.form_data.get("major_course_grades", {}).get(course, "B")
            grades.append(st.selectbox(f"{course} grade", grade_options, index=option_index(grade_options, previous, 4), key=f"grade_{course}"))
    st.session_state.form_data["completed_grades"] = grades
    st.session_state.form_data["major_course_grades"] = dict(zip(st.session_state.form_data["completed_courses"], grades))

    st.session_state.form_data["current_courses"] = st.multiselect(
        "Current Semester Courses",
        OPTIONS["course_titles"],
        default=[c for c in st.session_state.form_data["current_courses"] if c in OPTIONS["course_titles"]],
    )
    st.session_state.form_data["core_subjects_taken"] = st.multiselect(
        "Core Subjects Taken",
        OPTIONS["course_titles"],
        default=[c for c in st.session_state.form_data["core_subjects_taken"] if c in OPTIONS["course_titles"]],
    )
    st.session_state.form_data["core_subjects_missing"] = st.multiselect(
        "Core Subjects Missing",
        OPTIONS["course_titles"],
        default=[c for c in st.session_state.form_data["core_subjects_missing"] if c in OPTIONS["course_titles"]],
    )
    st.session_state.form_data["electives_taken"] = st.multiselect(
        "Electives Taken",
        OPTIONS["course_titles"],
        default=[c for c in st.session_state.form_data["electives_taken"] if c in OPTIONS["course_titles"]],
    )
    st.session_state.form_data["academic_weaknesses"] = ", ".join(
        st.multiselect("Academic Weaknesses", OPTIONS["course_titles"], default=sanitize_and_split(st.session_state.form_data["academic_weaknesses"]))
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("⬅️ Back"):
            prev_step()
            st.rerun()
    with col2:
        if st.button("Next ➡️"):
            next_step()
            st.rerun()

# Step 3: Skills
elif st.session_state.step == 3:
    st.header("Step 3: Skills & Certifications")
    
    st.session_state.form_data["technical_skills"] = st.multiselect(
        "Technical Skills",
        OPTIONS["technical_skills"],
        default=[s for s in st.session_state.form_data["technical_skills"] if s in OPTIONS["technical_skills"]],
    )
    
    soft_skills_options = OPTIONS["soft_skills"]
    st.session_state.form_data["soft_skills"] = st.multiselect("Soft Skills", soft_skills_options, default=[s for s in st.session_state.form_data["soft_skills"] if s in soft_skills_options])
    
    st.session_state.form_data["languages"] = st.multiselect("Languages *", OPTIONS["languages"], default=[x for x in st.session_state.form_data["languages"] if x in OPTIONS["languages"]])
    st.session_state.form_data["certifications"] = st.multiselect("Certifications", OPTIONS["certifications"], default=[x for x in st.session_state.form_data["certifications"] if x in OPTIONS["certifications"]])

    col1, col2 = st.columns(2)
    with col1:
        if st.button("⬅️ Back"):
            prev_step()
            st.rerun()
    with col2:
        if st.button("Next ➡️"):
            next_step()
            st.rerun()

# Step 4: Personality
elif st.session_state.step == 4:
    st.header("Step 4: Personality & Interests")
    
    st.session_state.form_data["enjoy_tasks"] = ", ".join(st.multiselect("Tasks You Enjoy", OPTIONS["enjoy_tasks"], default=[x for x in sanitize_and_split(st.session_state.form_data["enjoy_tasks"]) if x in OPTIONS["enjoy_tasks"]]))
    st.session_state.form_data["hate_tasks"] = ", ".join(st.multiselect("Tasks You Dislike", OPTIONS["dislike_tasks"], default=[x for x in sanitize_and_split(st.session_state.form_data["hate_tasks"]) if x in OPTIONS["dislike_tasks"]]))
    
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.form_data["introvert_or_extrovert"] = st.radio("Are you?", ["introvert", "extrovert"], index=0 if st.session_state.form_data["introvert_or_extrovert"] == "introvert" else 1)
        st.session_state.form_data["teamwork_or_solo"] = st.radio("Preference?", ["teamwork", "solo"], index=0 if st.session_state.form_data["teamwork_or_solo"] == "teamwork" else 1)
    
    st.session_state.form_data["favourite_tech"] = st.multiselect("Favourite Technologies", OPTIONS["technical_skills"], default=[x for x in st.session_state.form_data["favourite_tech"] if x in OPTIONS["technical_skills"]])

    st.session_state.form_data["interests"] = st.multiselect("Career Interests", OPTIONS["industries"] + OPTIONS["technical_skills"][:40], default=[x for x in st.session_state.form_data["interests"] if x in OPTIONS["industries"] + OPTIONS["technical_skills"][:40]])

    st.session_state.form_data["industries_loved"] = st.multiselect("Industries You Love", OPTIONS["industries"], default=[x for x in st.session_state.form_data["industries_loved"] if x in OPTIONS["industries"]])
    
    st.session_state.form_data["hobbies"] = st.multiselect("Hobbies", OPTIONS["hobbies"], default=[x for x in st.session_state.form_data["hobbies"] if x in OPTIONS["hobbies"]])

    col1, col2 = st.columns(2)
    with col1:
        if st.button("⬅️ Back"):
            prev_step()
            st.rerun()
    with col2:
        if st.button("Next ➡️"):
            next_step()
            st.rerun()

# Step 5: Career Preferences
elif st.session_state.step == 5:
    st.header("Step 5: Career Preferences")
    
    career_options = OPTIONS["career_tracks"]
    career_goal = st.selectbox("Career Goal *", career_options, index=career_options.index(st.session_state.form_data["desired_career_path"]) if st.session_state.form_data["desired_career_path"] in career_options else 0)
    st.session_state.form_data["desired_career_path"] = career_goal
    st.session_state.form_data["preferred_track"] = career_goal
    role_options_by_career = OPTIONS.get("preferred_job_roles_by_career_path", PREFERRED_JOB_ROLES_BY_CAREER_PATH)
    role_options = role_options_by_career.get(career_goal, [])
    current_role = st.session_state.form_data.get("desired_job_role", "")
    preferred_role = st.selectbox("Preferred Job Role *", role_options, index=option_index(role_options, current_role))
    st.session_state.form_data["desired_job_role"] = preferred_role
    st.session_state.form_data["preferred_job_roles"] = [preferred_role] if preferred_role else []
    st.session_state.form_data["dream_job"] = preferred_role

    st.session_state.form_data["target_company"] = st.selectbox("Target Company", OPTIONS["companies"], index=option_index(OPTIONS["companies"], st.session_state.form_data["target_company"]))
    
    st.session_state.form_data["preferred_country"] = "Egypt"
    st.session_state.form_data["preferred_location"] = st.selectbox("Preferred Location", OPTIONS["locations"], index=option_index(OPTIONS["locations"], st.session_state.form_data["preferred_location"]))
    
    st.session_state.form_data["work_type"] = st.selectbox("Preferred Work Type", OPTIONS["work_types"], index=option_index(OPTIONS["work_types"], st.session_state.form_data["work_type"]))

    col1, col2 = st.columns(2)
    with col1:
        if st.button("⬅️ Back"):
            prev_step()
            st.rerun()
    with col2:
        if st.button("Next ➡️"):
            next_step()
            st.rerun()

# Step 6: Experience
elif st.session_state.step == 6:
    st.header("Step 6: Experience & Activities")
    
    st.session_state.form_data["external_courses"] = st.multiselect("External Courses", OPTIONS["course_titles"], default=[x for x in st.session_state.form_data["external_courses"] if x in OPTIONS["course_titles"]])
    st.session_state.form_data["internships"] = st.multiselect("Internship Roles", OPTIONS["internship_roles"], default=[x for x in st.session_state.form_data["internships"] if x in OPTIONS["internship_roles"]])
    st.session_state.form_data["projects"] = st.multiselect("Project Types", OPTIONS["project_types"], default=[x for x in st.session_state.form_data["projects"] if x in OPTIONS["project_types"]])
    st.session_state.form_data["volunteer_work"] = st.multiselect("Volunteer / Activities", OPTIONS["volunteer_activities"], default=[x for x in st.session_state.form_data["volunteer_work"] if x in OPTIONS["volunteer_activities"]])
    
    st.session_state.form_data["github_link"] = st.text_input("GitHub/Portfolio Link", st.session_state.form_data["github_link"])

    col1, col2 = st.columns(2)
    with col1:
        if st.button("⬅️ Back"):
            prev_step()
            st.rerun()
    with col2:
        if st.button("Next ➡️"):
            next_step()
            st.rerun()

# Step 7: Learning Style & Submit
elif st.session_state.step == 7:
    st.header("Step 7: Learning Style & Goals")
    
    col1, col2 = st.columns(2)
    with col1:
        learning_styles = OPTIONS["learning_styles"]
        st.session_state.form_data["learning_style"] = st.selectbox("Learning Style", learning_styles, index=learning_styles.index(st.session_state.form_data["learning_style"]) if st.session_state.form_data["learning_style"] in learning_styles else 0)
        
        learning_speeds = OPTIONS["learning_speeds"]
        st.session_state.form_data["learning_speed"] = st.selectbox("Learning Speed", learning_speeds, index=learning_speeds.index(st.session_state.form_data["learning_speed"]) if st.session_state.form_data["learning_speed"] in learning_speeds else 1)
    
    with col2:
        st.session_state.form_data["daily_hours"] = st.selectbox("Daily Study Hours", [1, 2, 3, 4, 5, 6], index=max(0, min(5, [1, 2, 3, 4, 5, 6].index(st.session_state.form_data["daily_hours"]) if st.session_state.form_data["daily_hours"] in [1, 2, 3, 4, 5, 6] else 1)))
        st.session_state.form_data["weekly_days"] = st.slider("Days per Week", 1, 7, st.session_state.form_data["weekly_days"])
        
    current_career = st.session_state.form_data["desired_career_path"]
    goals_6_by_career = OPTIONS.get("goal_6_months_by_career_path", GOAL_6_MONTHS_BY_CAREER_PATH)
    goals_2_by_career = OPTIONS.get("goal_2_years_by_career_path", GOAL_2_YEARS_BY_CAREER_PATH)
    goal_6_options = [""] + goals_6_by_career.get(current_career, [])
    goal_2_options = [""] + goals_2_by_career.get(current_career, [])
    st.session_state.form_data["goal_6_months"] = st.selectbox("Goal for next 6 months", goal_6_options, index=option_index(goal_6_options, st.session_state.form_data["goal_6_months"]))
    st.session_state.form_data["goal_2_years"] = st.selectbox("Goal for next 2 years", goal_2_options, index=option_index(goal_2_options, st.session_state.form_data["goal_2_years"]))
    st.session_state.form_data["why_this_career"] = st.selectbox("Why this career?", [""] + OPTIONS["why_this_career"], index=option_index([""] + OPTIONS["why_this_career"], st.session_state.form_data["why_this_career"]))
    st.session_state.form_data["biggest_challenge"] = st.selectbox("Biggest Challenge", OPTIONS["challenges"], index=option_index(OPTIONS["challenges"], st.session_state.form_data["biggest_challenge"]))
    st.session_state.form_data["grad_year"] = st.number_input("Expected Graduation Year *", 2020, 2100, int(st.session_state.form_data["grad_year"]))
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("⬅️ Back"):
            prev_step()
            st.rerun()
    with col2:
        if st.button("Create My Digital Twin", type="primary", use_container_width=True):
            
            # Prepare Payload
            payload = st.session_state.form_data.copy()
            # Ensure student_id is present (even if dummy, backend overrides)
            payload["student_id"] = "NEW" 
            errors = required_profile_errors(payload)
            if errors:
                for error in errors:
                    st.error(error)
                st.stop()
            
            with st.spinner("Analyzing profile, predicting career, and generating roadmap..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/create_digital_twin",
                        json=payload,
                        headers=auth_headers(),
                        timeout=120,
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        st.session_state.result = result
                        st.session_state.step = 8 # Move to results page
                        st.rerun()
                    else:
                        st.error(f"Error: {response.text}")
                except Exception as e:
                    st.error(f"Connection Error: {e}")

# Step 8: Results
elif st.session_state.step == 8:
    if 'result' in st.session_state:
        res = st.session_state.result
        dt = res.get("digital_twin", {})
        
        st.success("Digital Twin created successfully.")
        
        # Save ID and trigger redirect
        st.session_state["student_id"] = res.get('student_id')
        st.session_state["go_to_results"] = True
        st.switch_page("pages/2_Results.py")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("Recommended Career Track")
            st.info(f"**{dt.get('best_track', 'Unknown')}**")
            
            st.subheader("Top Career Predictions")
            # Mocking probabilities if not in simple response, or extracting if available
            # The current pipeline returns 'best_track'. 
            # If 'top_careers' is added to pipeline output, display it here.
            # For now, we show the best track.
            
            st.subheader("Recommended Courses")
            for course in dt.get("recommended_courses", []):
                st.write(f"- {course}")
                
            st.subheader("Missing Skills")
            st.write(", ".join(dt.get("missing_skills", [])))
            
        with col2:
            st.subheader("Recommended Roles")
            for role in dt.get("recommended_job_roles", []):
                st.write(f"- {role}")
                
            st.subheader("Target Companies")
            for comp in dt.get("recommended_companies", []):
                st.write(f"- {comp}")
                
            # PDF Download
            pdf_url = res.get("pdf_url")
            if pdf_url:
                # In a real deployed scenario, this URL needs to be reachable.
                # For localhost, the API serves generated reports from /pdf_reports/...
                # We can try to fetch the content if it's a relative path or construct full URL
                full_pdf_url = f"{API_BASE_URL}{pdf_url}"
                try:
                    pdf_resp = requests.get(full_pdf_url, headers=auth_headers(), timeout=20)
                    if pdf_resp.status_code == 200:
                        st.download_button(
                            label="Download PDF Report",
                            data=pdf_resp.content,
                            file_name=f"{res.get('student_id')}_report.pdf",
                            mime="application/pdf"
                        )
                    else:
                        st.warning("PDF generated but could not be downloaded directly.")
                except:
                     st.warning("Could not connect to download PDF.")

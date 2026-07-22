import json
import html
import os
import textwrap

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st
import streamlit.components.v1 as components
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))
from auth_client import API_BASE_URL, auth_headers, render_user_sidebar, require_auth
from theme import apply_theme


st.set_page_config(
    page_title="Digital Twin | Results",
    page_icon="DT",
    layout="wide",
    initial_sidebar_state="collapsed",
)
current_theme = apply_theme(default_theme="light", show_toggle=False)

user = require_auth()
render_user_sidebar()
IS_EMBEDDED = st.query_params.get("embedded") == "true" or st.query_params.get("embed") == "true"

if IS_EMBEDDED:
    st.markdown(
        textwrap.dedent("""
        <style>
            [data-testid="stSidebar"], [data-testid="stHeader"] { display: none; }
            .main { padding-top: 0 !important; }
            footer { visibility: hidden; }
            .block-container { padding-top: 1rem; padding-bottom: 1rem; max-width: 100%; }
        </style>
        """).strip(),
        unsafe_allow_html=True,
    )

st.markdown(
    textwrap.dedent("""
    <style>
        :root {
            --result-panel: color-mix(in srgb, var(--surface) 94%, var(--bg));
            --result-panel-soft: color-mix(in srgb, var(--surface-soft) 86%, var(--surface));
            --result-line: color-mix(in srgb, var(--border) 82%, var(--primary));
            --result-green: #20b486;
            --result-amber: #f59e0b;
            --result-red: #ef4444;
            --result-violet: #8b5cf6;
        }
        [data-testid="stAppViewContainer"] {
            background:
                linear-gradient(180deg, color-mix(in srgb, var(--primary) 9%, var(--bg)) 0%, var(--bg) 34%, var(--bg) 100%) !important;
        }
        .block-container {
            padding-left: clamp(1rem, 2.5vw, 2.2rem) !important;
            padding-right: clamp(1rem, 2.5vw, 2.2rem) !important;
        }
        div[data-testid="stVerticalBlock"] > div:has(.result-shell) {
            gap: 0.85rem;
        }
        .result-shell {
            max-width: 1240px;
            margin: 0 auto;
        }
        .result-hero {
            display: grid;
            grid-template-columns: minmax(0, 1.4fr) minmax(260px, 0.6fr);
            gap: 1rem;
            align-items: stretch;
            margin-bottom: 1rem;
        }
        .result-hero-main,
        .result-hero-side,
        .section-panel {
            background: linear-gradient(145deg, var(--result-panel), color-mix(in srgb, var(--surface-soft) 36%, var(--surface)));
            border: 1px solid var(--result-line);
            border-radius: 8px;
            box-shadow: 0 18px 42px var(--shadow);
        }
        .result-hero-main {
            padding: 1.35rem 1.45rem;
            position: relative;
            overflow: hidden;
        }
        .result-hero-main::before {
            content: "";
            position: absolute;
            inset: 0 0 auto 0;
            height: 4px;
            background: linear-gradient(90deg, var(--primary), var(--result-green), var(--result-amber));
        }
        .result-eyebrow {
            margin: 0 0 0.35rem;
            color: var(--primary) !important;
            font-size: 0.78rem;
            font-weight: 850;
            text-transform: uppercase;
            letter-spacing: 0;
        }
        .result-title {
            margin: 0;
            color: var(--text) !important;
            font-size: clamp(1.55rem, 2.6vw, 2.35rem);
            line-height: 1.12;
            letter-spacing: 0;
            font-weight: 900;
        }
        .result-subtitle {
            margin: 0.65rem 0 0;
            color: var(--muted) !important;
            line-height: 1.6;
            max-width: 850px;
        }
        .result-hero-side {
            padding: 1rem;
            display: grid;
            gap: 0.65rem;
        }
        .mini-stat {
            display: flex;
            justify-content: space-between;
            gap: 0.8rem;
            align-items: center;
            border: 1px solid var(--border);
            background: var(--result-panel-soft);
            border-radius: 8px;
            padding: 0.7rem 0.78rem;
        }
        .mini-stat span {
            color: var(--muted) !important;
            font-size: 0.82rem;
            font-weight: 700;
        }
        .mini-stat strong {
            color: var(--text) !important;
            font-size: 0.9rem;
            text-align: right;
            overflow-wrap: anywhere;
        }
        .metric-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.8rem;
            margin: 0.5rem 0 1rem;
        }
        .metric-card {
            background: var(--result-panel);
            padding: 1rem;
            border-radius: 8px;
            box-shadow: 0 10px 26px var(--shadow);
            border: 1px solid var(--result-line);
            min-height: 104px;
        }
        .metric-label {
            color: var(--muted) !important;
            font-size: 0.78rem;
            font-weight: 800;
            text-transform: uppercase;
            margin-bottom: 0.45rem;
        }
        .metric-value {
            color: var(--text) !important;
            font-size: clamp(1.1rem, 2vw, 1.55rem);
            font-weight: 900;
            line-height: 1.15;
            overflow-wrap: anywhere;
        }
        .metric-note {
            color: var(--muted) !important;
            font-size: 0.78rem;
            margin-top: 0.45rem;
            line-height: 1.35;
        }
        .insight-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.65rem;
            margin: 0.35rem 0 0.85rem;
        }
        .insight-grid.compact {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
        .insight-card {
            background: var(--result-panel-soft);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 0.78rem 0.82rem;
            min-height: 88px;
        }
        .insight-card span {
            display: block;
            color: var(--muted) !important;
            font-size: 0.76rem;
            font-weight: 800;
            text-transform: uppercase;
        }
        .insight-card strong {
            display: block;
            color: var(--text) !important;
            font-size: 1.22rem;
            font-weight: 900;
            margin: 0.22rem 0 0.12rem;
            overflow-wrap: anywhere;
        }
        .insight-card small {
            color: var(--muted) !important;
            font-size: 0.76rem;
            line-height: 1.35;
        }
        .chart-context {
            background: var(--result-panel-soft);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 0.75rem 0.85rem;
            margin: 0.35rem 0 0.8rem;
        }
        .chart-context strong {
            display: block;
            color: var(--text) !important;
            font-size: 0.9rem;
            margin-bottom: 0.18rem;
        }
        .chart-context p {
            margin: 0;
            color: var(--muted) !important;
            line-height: 1.45;
            font-size: 0.84rem;
        }
        .chart-chip-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
            margin-top: 0.55rem;
        }
        .chart-chip {
            border: 1px solid var(--border);
            background: var(--result-panel);
            color: var(--muted) !important;
            border-radius: 6px;
            padding: 0.28rem 0.46rem;
            font-size: 0.76rem;
            font-weight: 750;
        }
        .chart-chip b {
            color: var(--text) !important;
        }
        .section-panel {
            padding: 1rem;
            margin: 0.85rem 0;
        }
        .panel-head {
            display: flex;
            justify-content: space-between;
            gap: 1rem;
            align-items: flex-start;
            margin-bottom: 0.8rem;
        }
        .panel-head h3 {
            margin: 0;
            color: var(--text) !important;
            font-size: 1.05rem;
            font-weight: 900;
        }
        .panel-head p {
            margin: 0.25rem 0 0;
            color: var(--muted) !important;
            line-height: 1.5;
            font-size: 0.9rem;
        }
        .skill-tag {
            display: inline-block;
            padding: 0.35rem 0.6rem;
            border-radius: 6px;
            font-size: 0.82rem;
            margin: 0.2rem;
            background: color-mix(in srgb, var(--primary) 16%, var(--surface));
            color: var(--primary) !important;
            border: 1px solid var(--border);
            font-weight: 750;
        }
        .missing-tag {
            background: color-mix(in srgb, var(--result-red) 14%, var(--surface));
            color: var(--result-red) !important;
            border-color: color-mix(in srgb, var(--result-red) 38%, var(--border));
        }
        .job-box {
            background: linear-gradient(145deg, var(--result-panel), color-mix(in srgb, var(--surface-soft) 28%, var(--surface)));
            border: 1px solid var(--result-line);
            border-radius: 8px;
            padding: 1rem;
            margin-bottom: 0.75rem;
            color: var(--text) !important;
            box-shadow: 0 10px 28px var(--shadow);
        }
        .job-box strong {
            color: var(--text) !important;
            font-weight: 900;
        }
        .job-box span,
        .job-box small {
            color: var(--muted) !important;
            line-height: 1.55;
        }
        .result-card {
            background: var(--result-panel);
            border: 1px solid var(--result-line);
            border-radius: 8px;
            padding: 1rem;
            margin-bottom: 0.85rem;
            box-shadow: 0 10px 26px var(--shadow);
        }
        .result-card h4 {
            margin: 0 0 0.4rem 0;
            font-size: 1rem;
            color: var(--text) !important;
            font-weight: 900;
        }
        .result-card p {
            margin: 0.25rem 0;
            color: var(--muted) !important;
            line-height: 1.55;
        }
        .evidence-line {
            font-size: 0.82rem;
            color: var(--muted) !important;
            margin-top: 0.45rem;
        }
        .source-pill {
            display: inline-block;
            padding: 0.18rem 0.42rem;
            border-radius: 6px;
            background: color-mix(in srgb, var(--primary) 14%, var(--surface));
            color: var(--primary) !important;
            border: 1px solid var(--border);
            font-size: 0.75rem;
            font-weight: 700;
            margin-top: 0.45rem;
        }
        .source-link {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            min-height: 34px;
            padding: 0.42rem 0.65rem;
            border-radius: 6px;
            background: color-mix(in srgb, var(--primary) 16%, var(--surface));
            border: 1px solid color-mix(in srgb, var(--primary) 42%, var(--border));
            color: var(--primary) !important;
            text-decoration: none !important;
            font-weight: 850;
            font-size: 0.82rem;
            margin-top: 0.7rem;
        }
        .source-link:hover {
            background: var(--primary);
            color: white !important;
        }
        .result-notice {
            border-radius: 8px;
            border: 1px solid var(--border);
            background: var(--result-panel-soft);
            padding: 0.78rem 0.9rem;
            margin: 0.75rem 0;
            color: var(--text) !important;
            box-shadow: 0 8px 20px var(--shadow);
        }
        .result-notice strong {
            color: var(--text) !important;
            display: block;
            margin-bottom: 0.18rem;
            font-size: 0.9rem;
        }
        .result-notice span {
            color: var(--muted) !important;
            line-height: 1.45;
            font-size: 0.86rem;
        }
        .result-notice.success {
            border-color: color-mix(in srgb, var(--result-green) 42%, var(--border));
            background: color-mix(in srgb, var(--result-green) 10%, var(--surface));
        }
        .result-notice.warning {
            border-color: color-mix(in srgb, var(--result-amber) 46%, var(--border));
            background: color-mix(in srgb, var(--result-amber) 12%, var(--surface));
        }
        .result-notice.info {
            border-color: color-mix(in srgb, var(--primary) 38%, var(--border));
            background: color-mix(in srgb, var(--primary) 9%, var(--surface));
        }
        .quality-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 0.65rem;
        }
        .quality-item {
            background: var(--result-panel-soft);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 0.72rem;
        }
        .quality-item strong {
            color: var(--text) !important;
            display: block;
            font-size: 0.85rem;
            margin-bottom: 0.28rem;
            overflow-wrap: anywhere;
        }
        .quality-item span {
            color: var(--muted) !important;
            font-size: 0.78rem;
            line-height: 1.35;
            overflow-wrap: anywhere;
        }
        div[data-testid="stAlert"] {
            background: var(--result-panel-soft) !important;
            border: 1px solid var(--border) !important;
            border-radius: 8px !important;
            color: var(--text) !important;
        }
        div[data-testid="stAlert"] * {
            color: var(--text) !important;
        }
        div[data-testid="stExpander"] {
            background: var(--result-panel) !important;
            border: 1px solid var(--result-line) !important;
            border-radius: 8px !important;
            color: var(--text) !important;
        }
        div[data-testid="stExpander"] * {
            color: var(--text) !important;
        }
        div[data-testid="stDataFrame"],
        div[data-testid="stTable"] {
            background: var(--result-panel) !important;
            color: var(--text) !important;
            border: 1px solid var(--border) !important;
            border-radius: 8px !important;
        }
        div[data-testid="stDataFrame"] *,
        div[data-testid="stTable"] * {
            color: var(--text) !important;
        }
        div[data-testid="stPlotlyChart"] {
            background: var(--result-panel) !important;
            border: 1px solid var(--result-line);
            border-radius: 8px;
            padding: 0.65rem;
            box-shadow: 0 10px 26px var(--shadow);
        }
        div[data-testid="stPlotlyChart"] svg {
            background: transparent !important;
        }
        .stTabs [data-baseweb="tab-list"] {
            justify-content: center;
            gap: 0.55rem;
            background: var(--result-panel);
            border: 1px solid var(--result-line);
            border-radius: 8px;
            padding: 0.45rem;
            width: fit-content;
            margin: 0 auto 1rem;
            box-shadow: 0 10px 26px var(--shadow);
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 6px;
            color: var(--muted) !important;
            font-weight: 850;
            padding: 0.65rem 1rem;
        }
        .stTabs [aria-selected="true"] {
            background: var(--primary) !important;
            color: white !important;
        }
        .stTabs [aria-selected="true"] * {
            color: white !important;
        }
        a[data-testid="stBaseButton-secondary"],
        button[kind="secondary"] {
            background: var(--result-panel-soft) !important;
            border: 1px solid var(--border) !important;
            color: var(--text) !important;
            border-radius: 8px !important;
        }
        hr {
            border-color: var(--border) !important;
        }
        @media (max-width: 920px) {
            .result-hero,
            .metric-grid,
            .insight-grid,
            .insight-grid.compact,
            .quality-grid {
                grid-template-columns: 1fr;
            }
            .panel-head {
                display: block;
            }
        }
    </style>
    """).strip(),
    unsafe_allow_html=True,
)


def get_student_id():
    sid = st.query_params.get("student")
    if not sid:
        sid = st.session_state.get("student_id")
    if not sid:
        try:
            response = requests.get(f"{API_BASE_URL}/digital_twin/current", headers=auth_headers(), timeout=20)
            if response.status_code == 200:
                current = response.json()
                st.session_state["student_id"] = current.get("student_id")
                return current.get("student_id")
        except requests.RequestException:
            return None
    return sid


student_id = get_student_id()
if not student_id:
    st.error("No Student ID provided. Please return to the Student Portal.")
    st.stop()


tab_name = st.query_params.get("tab", "roadmap").lower()


@st.cache_data(ttl=60)
def load_data(sid):
    try:
        response = requests.get(f"{API_BASE_URL}/get_digital_twin/{sid}", headers=auth_headers(), timeout=20)
        if response.status_code == 200:
            return response.json()
        st.error(f"API returned {response.status_code}: {response.text}")
    except Exception as exc:
        st.error(f"Error connecting to API: {exc}")
    return None


data = load_data(student_id)
if not data:
    st.warning(f"Profile for {student_id} was not found or is still processing.")
    st.stop()

twin = data.get("digital_twin", {})
input_data = data.get("input_summary", {})
result_sections = data.get("result_sections") or twin.get("result_sections", {})


def as_list(value):
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item) for item in value if str(item).strip()]
    return [str(value)] if str(value).strip() else []


def safe_text(value):
    return html.escape(str(value or ""))


def clean_blocked_location(value):
    text = str(value or "").strip().casefold()
    return None if text in {"israel", "il", "+972"} or text.startswith("+972") else value


def render_html(markup):
    cleaned = textwrap.dedent(str(markup)).strip()
    cleaned = "\n".join(line.strip() for line in cleaned.splitlines())
    st.markdown(cleaned, unsafe_allow_html=True)


def skill_key(value):
    return "".join(ch for ch in str(value or "").casefold() if ch.isalnum() or ch in {"#", "+"})


def get_section(name):
    if isinstance(result_sections, dict):
        section = result_sections.get(name, {})
        return section if isinstance(section, dict) else {}
    return {}


def get_skills_readiness_section():
    section = get_section("skills_readiness")
    if section:
        section = dict(section)
        required_keys = {skill_key(skill) for skill in as_list(section.get("required_skills"))}
        missing_keys = {skill_key(skill) for skill in as_list(section.get("missing_skills"))}
        filtered_skills = []
        for item in section.get("missing_skill_recommendations", []):
            skill = item.get("skill") if isinstance(item, dict) else item
            key = skill_key(skill)
            if key in missing_keys or key in required_keys:
                filtered_skills.append(item)
        if not filtered_skills and section.get("missing_skills"):
            filtered_skills = [
                {
                    "skill": skill,
                    "priority_score": 70,
                    "reason": "Required for the selected target track and missing from submitted technical skills.",
                }
                for skill in as_list(section.get("missing_skills"))
            ]
        section["missing_skill_recommendations"] = filtered_skills
        return section

    required = as_list(twin.get("required_skills"))
    current = as_list(twin.get("current_skills") or input_data.get("technical_skills"))
    missing = as_list(twin.get("missing_skills"))
    current_keys = {skill_key(skill) for skill in current}
    matching = [skill for skill in required if skill_key(skill) in current_keys]
    coverage = round((len(matching) / max(len(required), 1)) * 100) if required else 0
    probabilities = twin.get("career_probabilities", {})
    target_track = twin.get("best_track", "N/A")
    return {
        "title": "Skills",
        "target_track": target_track,
        "readiness_score": coverage,
        "skill_coverage_percentage": coverage,
        "profile_fit_percentage": round(float(probabilities.get(target_track, 0)) * 100) if probabilities else 0,
        "required_skills": required,
        "matching_skills": matching,
        "missing_skills": missing,
        "missing_skill_recommendations": [{"skill": skill, "priority_score": 70, "reason": "Missing from submitted technical skills."} for skill in missing],
        "strengths": [{"name": skill, "category": "Submitted skill", "reason": "Provided in the student profile."} for skill in current],
        "soft_skills": as_list(input_data.get("soft_skills")),
        "career_probabilities": probabilities,
        "input_quality": {
            "all_required_inputs_present": True,
            "missing_required_fields": [],
            "context_fields_used_count": 0,
            "required_fields": [],
            "context_fields_used": [],
        },
    }


def get_career_matches_section():
    section = get_section("career_matches")
    if section:
        return section
    return {
        "title": "Career Data",
        "target_track": twin.get("best_track", "N/A"),
        "recommended_roles": [{"role": role, "best_match_percentage": 0, "companies": []} for role in as_list(twin.get("recommended_job_roles"))],
        "target_companies": [{"company": company, "best_match_percentage": 0, "matched_roles": []} for company in as_list(twin.get("recommended_companies"))],
        "job_matches": twin.get("recommended_job_matches", []),
        "recommended_courses": twin.get("recommended_course_items", []),
        "recommended_certifications": as_list(twin.get("recommended_certifications")),
        "dataset_alignment": {
            "courses_loaded": twin.get("data_sources", {}).get("courses_loaded", 0),
            "jobs_loaded": twin.get("data_sources", {}).get("jobs_loaded", 0),
            "selected_courses": len(twin.get("recommended_course_items", [])),
            "selected_jobs": len(twin.get("recommended_job_matches", [])),
        },
    }


def render_tags(items, css_class="skill-tag", limit=None):
    values = as_list(items)
    if limit:
        values = values[:limit]
    for item in values:
        render_html(f'<span class="{css_class}">{safe_text(item)}</span>')


def format_input_value(value):
    if isinstance(value, list):
        return ", ".join(str(item) for item in value)
    return str(value or "Not provided")


def coerce_percent(value, probability=False):
    try:
        number = float(str(value).strip().rstrip("%"))
    except (TypeError, ValueError):
        number = 0.0
    if probability and number <= 1:
        number *= 100
    return max(0.0, min(100.0, number))


def percent_label(value, probability=False):
    return f"{coerce_percent(value, probability=probability):.0f}%"


def render_result_hero(title, subtitle, eyebrow, side_items):
    side_html = "".join(
        f"""
        <div class="mini-stat">
            <span>{safe_text(label)}</span>
            <strong>{safe_text(value)}</strong>
        </div>
        """
        for label, value in side_items
    )
    render_html(
        f"""
        <div class="result-shell">
            <div class="result-hero">
                <section class="result-hero-main">
                    <p class="result-eyebrow">{safe_text(eyebrow)}</p>
                    <h1 class="result-title">{safe_text(title)}</h1>
                    <p class="result-subtitle">{safe_text(subtitle)}</p>
                </section>
                <aside class="result-hero-side">
                    {side_html}
                </aside>
            </div>
        </div>
        """
    )


def render_metric_grid(metrics):
    cards = "".join(
        f"""
        <div class="metric-card">
            <div class="metric-label">{safe_text(label)}</div>
            <div class="metric-value">{safe_text(value)}</div>
            <div class="metric-note">{safe_text(note)}</div>
        </div>
        """
        for label, value, note in metrics
    )
    render_html(
        f"""
        <div class="result-shell">
            <div class="metric-grid">{cards}</div>
        </div>
        """
    )


def render_insight_grid(items, compact=False):
    grid_class = "insight-grid compact" if compact else "insight-grid"
    cards = "".join(
        f"""
        <div class="insight-card">
            <span>{safe_text(label)}</span>
            <strong>{safe_text(value)}</strong>
            <small>{safe_text(note)}</small>
        </div>
        """
        for label, value, note in items
    )
    render_html(f'<div class="{grid_class}">{cards}</div>')


def render_chart_context(title, message, chips=None):
    chips = chips or []
    chips_html = "".join(
        f'<span class="chart-chip">{safe_text(label)}: <b>{safe_text(value)}</b></span>'
        for label, value in chips
    )
    render_html(
        f"""
        <div class="chart-context">
            <strong>{safe_text(title)}</strong>
            <p>{safe_text(message)}</p>
            {f'<div class="chart-chip-row">{chips_html}</div>' if chips_html else ''}
        </div>
        """
    )


def render_panel_header(title, subtitle="", meta=""):
    meta_html = f'<span class="source-pill">{safe_text(meta)}</span>' if meta else ""
    render_html(
        f"""
        <div class="panel-head">
            <div>
                <h3>{safe_text(title)}</h3>
                {f'<p>{safe_text(subtitle)}</p>' if subtitle else ''}
            </div>
            {meta_html}
        </div>
        """
    )


def render_quality_grid(items, limit=12):
    cells = []
    for item in items[:limit]:
        if isinstance(item, dict):
            field = item.get("field", "Field")
            provided = item.get("provided")
            value = item.get("value")
            state = "Present" if provided is True else ("Missing" if provided is False else "Used")
        else:
            field = str(item)
            state = "Used"
            value = ""
        cells.append(
            f"""
            <div class="quality-item">
                <strong>{safe_text(field).replace("_", " ").title()} - {safe_text(state)}</strong>
                <span>{safe_text(format_input_value(value))}</span>
            </div>
            """
        )
    render_html(
        f'<div class="quality-grid">{"".join(cells)}</div>',
    )


def render_notice(kind, title, message):
    safe_kind = kind if kind in {"success", "warning", "info"} else "info"
    render_html(
        f"""
        <div class="result-notice {safe_kind}">
            <strong>{safe_text(title)}</strong>
            <span>{safe_text(message)}</span>
        </div>
        """
    )


def chart_colors():
    if current_theme == "dark":
        return {
            "text": "#e2ecff",
            "muted": "#9ab0d3",
            "grid": "#2e446d",
            "primary": "#66a3ff",
            "surface": "#111b2e",
            "green": "#34d399",
            "amber": "#fbbf24",
            "red": "#fb7185",
            "bar_soft": "#273958",
        }
    return {
        "text": "#17233a",
        "muted": "#5d6b82",
        "grid": "#d5e3ff",
        "primary": "#2a6df4",
        "surface": "#ffffff",
        "green": "#16a34a",
        "amber": "#d97706",
        "red": "#dc2626",
        "bar_soft": "#b8c9f2",
    }


def render_compact_header():
    name = input_data.get("full_name") or twin.get("student_name") or student_id
    track = twin.get("best_track", "N/A")
    department = input_data.get("department", "N/A")
    st.title(f"Digital Twin: {name}")
    st.markdown(f"**Target Career:** {track} | **Department:** {department}")
    st.divider()


def render_dynamic_skills_section(section):
    roadmap = twin.get("roadmap") or {"phases": twin.get("roadmap_phases", [])}
    payload = {
        "studentId": student_id,
        "name": input_data.get("full_name") or twin.get("student_name") or student_id,
        "department": input_data.get("department") or "N/A",
        "academicLevel": input_data.get("academic_level") or input_data.get("academic_year") or "N/A",
        "gpa": input_data.get("gpa", "N/A"),
        "targetTrack": section.get("target_track") or twin.get("best_track") or "Career Path",
        "currentSkills": as_list(input_data.get("technical_skills") or twin.get("current_skills")),
        "matchingSkills": as_list(section.get("matching_skills")),
        "learnedSkills": as_list(twin.get("learned_skills") or roadmap.get("learned_skills")),
        "requiredSkills": as_list(section.get("required_skills") or roadmap.get("required_skills")),
        "missingSkills": as_list(section.get("missing_skills") or roadmap.get("missing_skills")),
        "skillProgress": section.get("skill_progress")
        if isinstance(section.get("skill_progress"), list)
        else twin.get("skill_progress")
        if isinstance(twin.get("skill_progress"), list)
        else roadmap.get("skill_progress")
        if isinstance(roadmap.get("skill_progress"), list)
        else [],
        "roadmapSkills": [
            skill
            for phase in roadmap.get("phases", [])
            for skill in as_list(phase.get("skills"))
            if ":" not in str(skill)
        ],
        "phases": roadmap.get("phases", []),
    }
    payload_json = json.dumps(payload, ensure_ascii=True).replace("</", "<\\/")

    colors = chart_colors()
    html_doc = f"""
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  :root {{
    --bg: transparent;
    --panel: {colors["surface"]};
    --soft: {colors["bar_soft"]};
    --primary: {colors["primary"]};
    --text: {colors["text"]};
    --muted: {colors["muted"]};
    --green: {colors["green"]};
    --amber: {colors["amber"]};
    --red: {colors["red"]};
    --border: {colors["grid"]};
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: "Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, Arial, sans-serif;
  }}
  .skills-shell {{ max-width: 1180px; margin: 0 auto; padding: 4px 0 24px; }}
  .hero, .panel, .metric {{
    border: 1px solid var(--border);
    border-radius: 8px;
    background: var(--panel);
    box-shadow: 0 10px 26px rgba(16, 24, 40, 0.06);
  }}
  .hero {{ padding: 22px; margin-bottom: 14px; }}
  .hero h1 {{ margin: 0; font-size: clamp(1.7rem, 3vw, 2.35rem); line-height: 1.1; letter-spacing: 0; }}
  .hero p {{ margin: 8px 0 0; color: var(--muted); line-height: 1.55; }}
  .meta {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; margin-top: 16px; }}
  .metric {{ padding: 12px; }}
  .metric span {{ display: block; color: var(--muted); font-size: .72rem; font-weight: 800; text-transform: uppercase; }}
  .metric strong {{ display: block; margin-top: 4px; font-size: .95rem; overflow-wrap: anywhere; }}
  .grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }}
  .panel {{ padding: 16px; min-height: 190px; }}
  .panel h2 {{ margin: 0 0 12px; font-size: 1rem; letter-spacing: 0; }}
  .count-row {{ display: flex; gap: 8px; align-items: center; flex-wrap: wrap; margin-bottom: 10px; }}
  .count {{ color: var(--muted); font-size: .82rem; font-weight: 800; }}
  .delta {{ display: none; border-radius: 999px; padding: 3px 8px; font-size: .78rem; font-weight: 900; }}
  .delta.show {{ display: inline-flex; }}
  .delta.minus {{ color: var(--red); background: color-mix(in srgb, var(--red) 12%, transparent); }}
  .delta.plus {{ color: var(--primary); background: color-mix(in srgb, var(--primary) 12%, transparent); }}
  .tags {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  .tag {{ border: 1px solid var(--border); border-radius: 6px; padding: 7px 9px; background: color-mix(in srgb, var(--primary) 8%, var(--panel)); font-weight: 800; font-size: .82rem; }}
  .tag.missing {{ color: var(--red); background: color-mix(in srgb, var(--red) 9%, var(--panel)); }}
  .tag.learned {{ color: var(--primary); background: color-mix(in srgb, var(--primary) 9%, var(--panel)); }}
  .tag.progress {{ color: var(--amber); background: color-mix(in srgb, var(--amber) 10%, var(--panel)); }}
  .progress-list {{ display: grid; gap: 10px; }}
  .skill-row {{ border: 1px solid var(--border); border-radius: 8px; background: color-mix(in srgb, var(--panel) 84%, transparent); padding: 10px; }}
  .skill-row-top {{ display: flex; justify-content: space-between; gap: 12px; color: var(--text); font-size: .84rem; font-weight: 850; }}
  .bar {{ height: 7px; overflow: hidden; border-radius: 999px; background: color-mix(in srgb, var(--border) 55%, transparent); margin-top: 8px; }}
  .bar span {{ display: block; height: 100%; border-radius: inherit; background: linear-gradient(90deg, var(--green), var(--primary)); }}
  .empty {{ color: var(--muted); line-height: 1.5; font-weight: 750; }}
  @media (max-width: 820px) {{ .meta, .grid {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<div class="skills-shell">
  <section class="hero">
    <h1>Skills</h1>
    <p id="summary"></p>
    <div class="meta">
      <div class="metric"><span>Student</span><strong id="studentName"></strong></div>
      <div class="metric"><span>Department</span><strong id="department"></strong></div>
      <div class="metric"><span>Academic Level</span><strong id="academicLevel"></strong></div>
      <div class="metric"><span>Target Track</span><strong id="targetTrack"></strong></div>
    </div>
  </section>
  <div class="grid">
    <section class="panel">
      <h2>Missing Skills</h2>
      <div class="count-row"><span class="count" id="missingCount"></span><span class="delta minus" id="missingDelta"></span></div>
      <div class="tags" id="missingSkills"></div>
    </section>
    <section class="panel">
      <h2>Learned Skills</h2>
      <div class="count-row"><span class="count" id="learnedCount"></span><span class="delta plus" id="learnedDelta"></span></div>
      <div class="tags" id="learnedSkills"></div>
    </section>
    <section class="panel">
      <h2>Avatar Skill Lamps</h2>
      <div class="progress-list" id="roadmapProgress"></div>
    </section>
  </div>
</div>
<script>
const PAYLOAD = {payload_json};
const storageKey = "dt-roadmap-checklists-" + PAYLOAD.studentId;

function escapeHtml(value) {{
  return String(value ?? "").replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;").replaceAll("'", "&#39;");
}}
function asArray(value) {{
  if (Array.isArray(value)) return value.map(item => String(item ?? "").trim()).filter(Boolean);
  if (value === undefined || value === null) return [];
  const text = String(value).trim();
  return text ? [text] : [];
}}
function unique(items) {{
  const seen = new Set();
  const out = [];
  asArray(items).forEach(item => {{
    const key = skillKey(item);
    if (key && !seen.has(key)) {{ seen.add(key); out.push(item); }}
  }});
  return out;
}}
function skillKey(value) {{ return String(value ?? "").toLowerCase().replace(/[^a-z0-9#+]/g, ""); }}
function slug(value) {{
  return String(value ?? "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 48) || "item";
}}
function cleanSkillName(value) {{
  const text = String(value ?? "").trim();
  return (!text || text.includes(":")) ? "" : text;
}}
function normalizeSkills(skills, fallbackSkills) {{
  const normalized = asArray(skills).map(cleanSkillName).filter(Boolean);
  return normalized.length ? normalized : asArray(fallbackSkills).filter(Boolean);
}}
function phaseSkillFallback(phase) {{
  const clean = asArray(phase.skills).map(cleanSkillName).filter(Boolean);
  return clean.length ? clean : [phase.tag || phase.title || PAYLOAD.targetTrack || "Roadmap"];
}}
function makeChecklistItem(phase, section, index, label, skills, fallbackSkills) {{
  const safeLabel = String(label || "Checklist item").trim() || "Checklist item";
  return {{
    id: `${{phase.id}}-${{section}}-${{index}}-${{slug(safeLabel)}}`,
    skills: normalizeSkills(skills, fallbackSkills)
  }};
}}
function courseDetail(course) {{
  return [
    course.provider || "Provider",
    course.level || "Level",
    course.match_percentage ? `Match ${{course.match_percentage}}%` : ""
  ].filter(Boolean).join(" | ");
}}
function courseSkills(course, fallbackSkills) {{
  const covered = asArray(course.covers_missing_skills).length ? course.covers_missing_skills : (asArray(course.supports_required_skills).length ? course.supports_required_skills : course.skills_covered);
  return normalizeSkills(covered, fallbackSkills);
}}
function buildChecklists(phase) {{
  const fallbackSkills = phaseSkillFallback(phase);
  const items = [];
  if (phase.id === "phase0" && Array.isArray(phase.confirmation_items)) {{
    phase.confirmation_items.forEach((item, index) => {{
      const label = String(item?.label || "Profile Field").trim();
      const value = String(item?.value || "Not provided").trim();
      items.push(makeChecklistItem(phase, "confirmation", index, `${{label}}: ${{value}}`, ["Profile Confirmation"], ["Profile Confirmation"]));
    }});
    return items;
  }}
  asArray(phase.skills).forEach((skill, index) => items.push(makeChecklistItem(
    phase,
    "skills",
    index,
    `Complete a focused practice task for ${{skill}}.`,
    [skill],
    fallbackSkills
  )));
  (Array.isArray(phase.courses) ? phase.courses : []).forEach((course, index) => {{
    if (course && typeof course === "object") items.push(makeChecklistItem(
      phase,
      "courses",
      index,
      `Complete course or lesson: ${{course.course_name || course.title || "Course"}}.`,
      courseSkills(course, fallbackSkills),
      fallbackSkills
    ));
  }});
  asArray(phase.projects).forEach((project, index) => items.push(makeChecklistItem(phase, "projects", index, `Build portfolio evidence: ${{project}}.`, fallbackSkills, fallbackSkills)));
  asArray(phase.actions).forEach((action, index) => items.push(makeChecklistItem(phase, "actions", index, action, fallbackSkills, fallbackSkills)));
  return items;
}}
function readCompleted() {{
  try {{
    const parsed = JSON.parse(localStorage.getItem(storageKey) || "[]");
    return new Set(Array.isArray(parsed) ? parsed : []);
  }} catch (error) {{
    return new Set();
  }}
}}
function calculateProgress() {{
  const completed = readCompleted();
  const stats = new Map();
  (PAYLOAD.phases || []).flatMap(buildChecklists).forEach(item => {{
    item.skills.forEach(skill => {{
      const key = skillKey(skill);
      if (!key || key === "profileconfirmation") return;
      if (!stats.has(key)) stats.set(key, {{ name: skill, done: 0, total: 0 }});
      const stat = stats.get(key);
      stat.total += 1;
      if (completed.has(item.id)) stat.done += 1;
    }});
  }});
  return stats;
}}
function progressFor(skill, stats) {{
  const key = skillKey(skill);
  const stat = stats.get(key);
  return stat && stat.total ? Math.round((stat.done / stat.total) * 100) : 0;
}}
function tagList(id, items, cssClass = "") {{
  const target = document.getElementById(id);
  target.innerHTML = items.length
    ? items.map(item => `<span class="tag ${{cssClass}}">${{escapeHtml(item)}}</span>`).join("")
    : `<span class="empty">No items in this group.</span>`;
}}
function progressList(id, rows) {{
  const target = document.getElementById(id);
  target.innerHTML = rows.length
    ? rows.map(row => `
      <div class="skill-row">
        <div class="skill-row-top"><span>${{escapeHtml(row.name)}}</span><strong>${{row.progress}}%</strong></div>
        <div class="bar"><span style="width:${{row.progress}}%"></span></div>
      </div>
    `).join("")
    : `<span class="empty">No progress yet.</span>`;
}}
function render() {{
  const stats = calculateProgress();
  const serverRows = Array.isArray(PAYLOAD.skillProgress) ? PAYLOAD.skillProgress : [];
  const serverProgress = new Map(serverRows.filter(row => row && typeof row === "object").map(row => [skillKey(row.name), Number(row.progress) || 0]));
  const required = unique(PAYLOAD.requiredSkills && PAYLOAD.requiredSkills.length ? PAYLOAD.requiredSkills : PAYLOAD.roadmapSkills);
  const learnedBase = unique(PAYLOAD.learnedSkills || []).filter(skill => required.map(skillKey).includes(skillKey(skill)));
  const learnedKeys = new Set(learnedBase.map(skillKey));
  const related = unique([...required, ...(PAYLOAD.roadmapSkills || []), ...Array.from(stats.values()).map(stat => stat.name), ...serverRows.map(row => row.name)]);
  const rows = related.map(skill => {{
    const id = skillKey(skill);
    const progress = Math.max(serverProgress.get(id) || 0, learnedKeys.has(id) ? 100 : progressFor(skill, stats));
    return {{ name: skill, progress }};
  }}).sort((a, b) => a.progress - b.progress || a.name.localeCompare(b.name));
  const learned = rows.filter(row => row.progress >= 100).map(row => row.name);
  const missing = rows.filter(row => row.progress < 100);
  const movedCount = rows.filter(row => !learnedKeys.has(skillKey(row.name)) && row.progress >= 100).length;

  document.getElementById("studentName").textContent = PAYLOAD.name;
  document.getElementById("department").textContent = PAYLOAD.department;
  document.getElementById("academicLevel").textContent = PAYLOAD.academicLevel;
  document.getElementById("targetTrack").textContent = PAYLOAD.targetTrack;
  document.getElementById("summary").textContent = `Skill progress is calculated from completed roadmap checklist tasks for ${{PAYLOAD.targetTrack}}.`;
  document.getElementById("missingCount").textContent = `${{missing.length}} missing`;
  document.getElementById("learnedCount").textContent = `${{learned.length}} learned`;
  document.getElementById("missingDelta").textContent = `-${{movedCount}}`;
  document.getElementById("learnedDelta").textContent = `+${{movedCount}}`;
  document.getElementById("missingDelta").classList.toggle("show", movedCount > 0);
  document.getElementById("learnedDelta").classList.toggle("show", movedCount > 0);
  tagList("missingSkills", missing.map(row => `${{row.name}} ${{row.progress}}%`), "missing");
  tagList("learnedSkills", learned, "learned");
  progressList("roadmapProgress", rows);
}}
render();
setInterval(render, 900);
window.addEventListener("storage", render);
</script>
</body>
</html>
"""
    components.html(html_doc, height=1120, scrolling=True)


def render_skills_readiness():
    section = get_skills_readiness_section()
    render_dynamic_skills_section(section)
    return
    quality = section.get("input_quality", {})

    name = input_data.get("full_name") or twin.get("student_name") or student_id
    target_track = section.get("target_track", "N/A")
    render_result_hero(
        "Skills",
        "A focused view of the student's current strengths, missing target skills, and next skills to learn from the submitted profile and dataset evidence.",
        f"{name} / {target_track}",
        [
            ("Student ID", student_id),
            ("Department", input_data.get("department", "N/A")),
            ("Academic Level", input_data.get("academic_level", "N/A")),
            ("GPA", input_data.get("gpa", "N/A")),
        ],
    )
    render_metric_grid(
        [
            ("Target Track", target_track, "Selected career direction"),
            ("Readiness", percent_label(section.get("readiness_score", 0)), "Skills, GPA, projects, courses"),
            ("Target Coverage", percent_label(section.get("skill_coverage_percentage", 0)), "Matched required skills"),
            ("Target Alignment", percent_label(section.get("profile_fit_percentage", 0)), "AI target signal"),
        ]
    )

    if quality.get("all_required_inputs_present", True):
        render_notice(
            "success",
            "Input coverage verified",
            "All required student inputs are present in this result.",
        )
    else:
        missing = ", ".join(as_list(quality.get("missing_required_fields")))
        render_notice("warning", "Missing required inputs", f"Missing fields: {missing}")

    required_skills = as_list(section.get("required_skills"))
    matching_skills = as_list(section.get("matching_skills"))
    missing_skills = as_list(section.get("missing_skills"))
    matching_keys = {skill_key(skill) for skill in matching_skills}
    missing_keys = {skill_key(skill) for skill in missing_skills}
    coverage_value = percent_label(section.get("skill_coverage_percentage", 0))

    col1, col2 = st.columns([1, 1])

    with col1:
        render_panel_header(
            "Target Coverage",
            "Roadmap skill lamps compared with completed roadmap tasks.",
            "Roadmap progress",
        )
        colors = chart_colors()
        render_insight_grid(
            [
                ("Required", len(required_skills), "Target skill checklist"),
                ("Learned", len(matching_skills), "Found in profile"),
                ("Missing", len(missing_skills), "Needs learning"),
                ("Coverage", coverage_value, "Learned / required"),
            ],
            compact=True,
        )
        render_chart_context(
            "How to read it",
            "Each bar is a required skill for the target track. Learned skills are complete, and all other required skills remain Missing until they reach 100%.",
            [("Learned", "100%"), ("Missing", "0-99%")],
        )

        skill_rows = []
        for skill in required_skills:
            key = skill_key(skill)
            if key in matching_keys:
                score, status, color = 100, "Learned", colors["primary"]
            elif key in missing_keys:
                score, status, color = 0, "Missing", colors["red"]
            else:
                score, status, color = 0, "Missing", colors["red"]
            skill_rows.append({"Skill": skill, "Score": score, "Status": status, "Color": color})

        if not skill_rows:
            for skill, score in (twin.get("skills", {}) or {}).items():
                score_value = coerce_percent(score, probability=True)
                skill_rows.append(
                    {
                        "Skill": skill,
                        "Score": score_value,
                        "Status": "Learned",
                        "Color": colors["primary"],
                    }
                )

        if skill_rows:
            df_skills = pd.DataFrame(skill_rows)
            df_skills["Rank"] = df_skills["Status"].map({"Missing": 0, "Learned": 1}).fillna(0)
            df_skills = df_skills.sort_values(["Rank", "Skill"], ascending=[True, True])
            chart_height = max(360, min(560, 130 + (len(df_skills) * 32)))
            fig = go.Figure(
                go.Bar(
                    x=df_skills["Score"],
                    y=df_skills["Skill"],
                    orientation="h",
                    marker_color=df_skills["Color"],
                    text=df_skills["Status"],
                    textposition="auto",
                    hovertemplate="<b>%{y}</b><br>Status: %{text}<br>Coverage: %{x:.0f}%<extra></extra>",
                )
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=colors["text"]),
                xaxis=dict(
                    title="Coverage signal",
                    range=[0, 105],
                    ticksuffix="%",
                    gridcolor=colors["grid"],
                    zerolinecolor=colors["grid"],
                    tickfont=dict(color=colors["muted"]),
                    title_font=dict(color=colors["muted"]),
                ),
                yaxis=dict(autorange="reversed", tickfont=dict(color=colors["text"])),
                showlegend=False,
                height=chart_height,
                margin=dict(l=20, r=30, t=10, b=30),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            render_notice("info", "No skill chart", "No skill data is available for the coverage chart.")

    with col2:
        render_panel_header(
            "Track Comparison",
            "Relative fit across the available career tracks.",
            "AI scoring",
        )
        probabilities = section.get("career_probabilities") or twin.get("career_probabilities", {})
        if probabilities:
            df_probs = pd.DataFrame(list(probabilities.items()), columns=["Career", "Match"])
            df_probs["Match"] = df_probs["Match"].apply(lambda value: coerce_percent(value, probability=False))
            if df_probs["Match"].max() <= 1:
                df_probs["Match"] = df_probs["Match"] * 100
            df_probs["Match"] = df_probs["Match"].clip(0, 100)
            df_probs = df_probs.sort_values("Match", ascending=False)
            top_match = df_probs.iloc[0]
            target_row = df_probs[df_probs["Career"].map(skill_key) == skill_key(target_track)]
            target_score = f"{target_row.iloc[0]['Match']:.0f}%" if not target_row.empty else "N/A"
            render_insight_grid(
                [
                    ("Best Fit", top_match["Career"], f"{top_match['Match']:.0f}% profile fit"),
                    ("Target Fit", target_score, target_track),
                    ("Compared Tracks", len(df_probs), "Available AI outputs"),
                    ("Signal", "AI + inputs", "Profile-level scoring"),
                ],
                compact=True,
            )
            colors = chart_colors()
            render_chart_context(
                "What this means",
                "The chart ranks available career tracks by how well the profile fits each track. The selected target track is highlighted so it is easy to compare against the strongest fit.",
                [("Highest", f"{top_match['Match']:.0f}%"), ("Target", target_score)],
            )
            df_probs["Color"] = [
                colors["primary"] if skill_key(career) == skill_key(target_track) else colors["bar_soft"]
                for career in df_probs["Career"]
            ]
            fig = go.Figure(
                go.Bar(
                    x=df_probs["Match"],
                    y=df_probs["Career"],
                    orientation="h",
                    marker_color=df_probs["Color"],
                    text=[f"{value:.0f}%" for value in df_probs["Match"]],
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate="<b>%{y}</b><br>Profile fit: %{x:.0f}%<extra></extra>",
                )
            )
            fig.update_layout(
                height=max(360, min(520, 140 + (len(df_probs) * 38))),
                margin=dict(l=20, r=48, t=10, b=30),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color=colors["text"]),
                xaxis=dict(
                    title="Profile fit",
                    range=[0, 105],
                    ticksuffix="%",
                    gridcolor=colors["grid"],
                    zerolinecolor=colors["grid"],
                    tickfont=dict(color=colors["muted"]),
                    title_font=dict(color=colors["muted"]),
                ),
                yaxis=dict(autorange="reversed", tickfont=dict(color=colors["text"])),
                showlegend=False,
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            render_notice("info", "No prediction chart", "No career prediction data is available.")

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        render_panel_header(
            "Strengths",
            "Skills already present in the submitted profile.",
            "Student input",
        )
        strengths = section.get("strengths", [])
        if strengths:
            for item in strengths[:10]:
                name = item.get("name") if isinstance(item, dict) else item
                category = item.get("category", "Strength") if isinstance(item, dict) else "Strength"
                reason = item.get("reason", "") if isinstance(item, dict) else ""
                render_html(
                    f"""
                    <div class="result-card">
                        <h4>{safe_text(name)}</h4>
                        <p>{safe_text(reason)}</p>
                        <span class="source-pill">{safe_text(category)}</span>
                    </div>
                    """
                )
        else:
            render_notice("info", "No strengths detected", "No strengths were detected from the submitted skills yet.")

    with col2:
        render_panel_header(
            "Missing Skills",
            "Required target skills not found in the submitted technical skills.",
            "Gap analysis",
        )
        missing = as_list(section.get("missing_skills"))
        if missing:
            render_tags(missing, "skill-tag missing-tag")
        else:
            render_notice("success", "No critical gaps", "No critical skill gaps were identified for the selected target.")

        render_panel_header(
            "Learned Skills",
            "Submitted skills that match the target skill set.",
        )
        matching = as_list(section.get("matching_skills"))
        if matching:
            render_tags(matching, "skill-tag")
        else:
            render_notice("info", "No learned target skills", "No submitted skill currently matches the required target skill set.")

    st.divider()
    render_panel_header(
        "Missing Skills",
        "Missing skills with supporting course and job evidence from the datasets.",
        "Dataset evidence",
    )
    missing_recommendations = section.get("missing_skill_recommendations", [])
    if missing_recommendations:
        for idx, item in enumerate(missing_recommendations):
            course_examples = ", ".join(as_list(item.get("course_examples"))[:3])
            job_examples = ", ".join(as_list(item.get("job_examples"))[:2])
            evidence = (
                f"{item.get('courses_available', 0)} course rows | "
                f"{item.get('jobs_requesting_skill', 0)} job rows"
            )
            render_html(
                f"""
                <div class="result-card">
                    <h4>{idx + 1}. {safe_text(item.get("skill"))} - Priority {safe_text(item.get("priority_score"))}%</h4>
                    <p>{safe_text(item.get("reason"))}</p>
                    <div class="evidence-line">Dataset evidence: {safe_text(evidence)}</div>
                    {f'<div class="evidence-line">Course examples: {safe_text(course_examples)}</div>' if course_examples else ''}
                    {f'<div class="evidence-line">Job examples: {safe_text(job_examples)}</div>' if job_examples else ''}
                </div>
                """
            )
    else:
        render_notice("success", "No missing skills", "No missing skills were found for the selected target.")

    st.divider()
    render_panel_header(
        "Input Sources",
        "Required and optional profile fields used by the AI and dataset matching.",
        f"{quality.get('context_fields_used_count', len(quality.get('context_fields_used', [])))} context fields",
    )
    required_fields = quality.get("required_fields", [])
    context_fields = quality.get("context_fields_used", [])
    if required_fields:
        render_panel_header("Core Profile Data", "Every required field used to generate this result.")
        render_quality_grid(required_fields)
    if context_fields:
        render_panel_header("Supporting Context", "Optional fields included in the AI and dataset matching.")
        render_quality_grid(context_fields, limit=18)


def render_career_matches():
    section = get_career_matches_section()
    alignment = section.get("dataset_alignment", {})

    name = input_data.get("full_name") or twin.get("student_name") or student_id
    target_track = section.get("target_track", twin.get("best_track", "N/A"))
    job_matches = section.get("job_matches") or []
    recommended_courses = section.get("recommended_courses") or []
    target_companies = section.get("target_companies") or []
    verified_links = sum(1 for job in job_matches if job.get("url") and job.get("link_verified"))
    render_result_hero(
        "Career Data",
        "Roles, companies, courses, and certifications selected for this student's target track and submitted profile.",
        f"{name} / {target_track}",
        [
            ("Target Track", target_track),
            ("Matched Jobs", alignment.get("selected_jobs", len(job_matches))),
            ("Work Type", input_data.get("work_type", "N/A")),
            ("Location", clean_blocked_location(input_data.get("preferred_location")) or clean_blocked_location(input_data.get("preferred_country")) or "N/A"),
        ],
    )
    render_metric_grid(
        [
            ("Selected Jobs", alignment.get("selected_jobs", len(job_matches)), "Best role matches"),
            ("Selected Courses", alignment.get("selected_courses", len(recommended_courses)), "Courses matched to gaps"),
            ("Target Companies", len(target_companies), "Companies from strongest matches"),
            ("Verified Links", verified_links, "Exact reachable job sources"),
        ]
    )

    col1, col2 = st.columns(2)
    with col1:
        render_panel_header(
            "Recommended Roles",
            "Roles selected from the strongest matched job evidence.",
            "Matched evidence",
        )
        roles = section.get("recommended_roles", [])
        if roles:
            for item in roles:
                companies = ", ".join(as_list(item.get("companies"))[:4])
                render_html(
                    f"""
                    <div class="result-card">
                        <h4>{safe_text(item.get("role"))}</h4>
                        <p>Best dataset match: {safe_text(item.get("best_match_percentage", 0))}%</p>
                        {f'<div class="evidence-line">Companies: {safe_text(companies)}</div>' if companies else ''}
                    </div>
                    """
                )
        else:
            render_notice("info", "No role matches", "No dataset-backed role recommendations were generated.")

    with col2:
        render_panel_header(
            "Target Companies",
            "Companies appearing in the strongest job matches.",
            "Matched evidence",
        )
        companies = target_companies
        if companies:
            for item in companies:
                roles = ", ".join(as_list(item.get("matched_roles"))[:4])
                locations = ", ".join(as_list(item.get("locations"))[:4])
                render_html(
                    f"""
                    <div class="result-card">
                        <h4>{safe_text(item.get("company"))}</h4>
                        <p>Best dataset match: {safe_text(item.get("best_match_percentage", 0))}%</p>
                        {f'<div class="evidence-line">Roles: {safe_text(roles)}</div>' if roles else ''}
                        {f'<div class="evidence-line">Locations: {safe_text(locations)}</div>' if locations else ''}
                    </div>
                    """
                )
        else:
            render_notice("info", "No target companies", "No dataset-backed target companies were found.")

    st.divider()
    render_panel_header(
        "Job Match Evidence",
        "The exact matched job entries used to recommend roles and companies.",
        "No generated jobs",
    )
    if not job_matches:
        render_notice("info", "No job matches", "No dataset-backed job matches were returned.")
    else:
        for idx, job in enumerate(job_matches):
            title = job.get("job_title", "Role")
            company = job.get("company", "Company")
            location = job.get("location", "Egypt")
            match = job.get("match_percentage", "N/A")
            required = ", ".join(as_list(job.get("required_skills"))[:6])
            covered = ", ".join(as_list(job.get("covered_skills"))[:5])
            missing = ", ".join(as_list(job.get("missing_skills"))[:5])
            link = job.get("url")
            link_label = job.get("link_label") or "Open verified job source"
            link_html = (
                f'<a class="source-link" href="{safe_text(link)}" target="_blank" rel="noopener noreferrer">{safe_text(link_label)}</a>'
                if link and job.get("link_verified")
                else ""
            )
            render_html(
                f"""
                <div class="job-box">
                    <strong>{safe_text(title)}</strong> at <strong>{safe_text(company)}</strong><br>
                    <span>{safe_text(location)} | Match: {safe_text(match)}% | Level: {safe_text(job.get("level", "N/A"))}</span><br>
                    <small>Required: {safe_text(required)}</small><br>
                    {f'<small>Skills: {safe_text(covered)}</small><br>' if covered else ''}
                    {f'<small>Still missing: {safe_text(missing)}</small><br>' if missing else ''}
                    <small>{safe_text(job.get("reason", ""))}</small>
                    {link_html}
                </div>
                """
            )

    st.divider()
    col1, col2 = st.columns([2, 1])
    with col1:
        render_panel_header(
            "Recommended Courses",
            "Courses selected from available course evidence to cover missing or required skills.",
            "Course evidence",
        )
        courses = recommended_courses
        if courses:
            for idx, course in enumerate(courses):
                skills = ", ".join(
                    as_list(course.get("covers_missing_skills"))
                    or as_list(course.get("supports_required_skills"))
                    or as_list(course.get("skills_covered"))[:5]
                )
                render_html(
                    f"""
                    <div class="result-card">
                        <h4>{safe_text(course.get("course_name", "Course"))}</h4>
                        <p>{safe_text(course.get("provider", "Provider"))} | {safe_text(course.get("level", "Level"))} | Match {safe_text(course.get("match_percentage", "N/A"))}%</p>
                        <p>{safe_text(course.get("reason", ""))}</p>
                        {f'<div class="evidence-line">Skills: {safe_text(skills)}</div>' if skills else ''}
                    </div>
                    """
                )
        else:
            render_notice("info", "No course matches", "No dataset-backed course recommendations were returned.")

    with col2:
        render_panel_header(
            "Certifications",
            "Certificates extracted from matched job preferences or track fallbacks.",
        )
        certifications = as_list(section.get("recommended_certifications"))
        if certifications:
            render_tags(certifications, "skill-tag")
        else:
            render_notice("info", "No certifications", "No certifications were extracted from matched jobs.")


def render_roadmap():
    roadmap = twin.get("roadmap") or {"phases": twin.get("roadmap_phases", [])}
    phases = roadmap.get("phases", [])
    if not phases:
        st.warning("No roadmap phases were generated for this profile.")
        return

    html_doc = build_roadmap_html(roadmap, twin, input_data, student_id, current_theme)
    height = min(1900, max(1180, 520 + len(phases) * 145))
    components.html(html_doc, height=height, scrolling=True)


def build_roadmap_html(roadmap, twin_data, profile, sid, theme):
    colors = {
        "light": {
            "bg": "#f8f9fa",
            "panel": "#ffffff",
            "panel_soft": "#f8fbff",
            "primary": "#0d6efd",
            "primary_dark": "#1a237e",
            "primary_soft": "#e7f1ff",
            "line": "#9ec5fe",
            "border": "#dbe7fb",
            "text": "#1f2937",
            "muted": "#667085",
            "success": "#198754",
            "warning": "#f59e0b",
            "danger": "#dc3545",
            "overlay": "rgba(15, 23, 42, 0.35)",
            "completed_bg": "#f0fff7",
            "completed_chip_bg": "#d1e7dd",
        },
        "dark": {
            "bg": "#0f172a",
            "panel": "#111b2e",
            "panel_soft": "#1a2742",
            "primary": "#66a3ff",
            "primary_dark": "#d8e8ff",
            "primary_soft": "#1f335b",
            "line": "#4f79bf",
            "border": "#2e446d",
            "text": "#e2ecff",
            "muted": "#9ab0d3",
            "success": "#22c55e",
            "warning": "#fbbf24",
            "danger": "#f87171",
            "overlay": "rgba(2, 6, 23, 0.7)",
            "completed_bg": "#162739",
            "completed_chip_bg": "#203a2c",
        },
    }.get(theme, {})
    payload = {
        "studentId": sid,
        "studentName": profile.get("full_name") or twin_data.get("student_name") or sid,
        "careerPath": roadmap.get("career_path") or twin_data.get("best_track") or "Career Path",
        "department": profile.get("department") or "N/A",
        "gpa": profile.get("gpa", "N/A"),
        "hoursPerWeek": roadmap.get("hours_per_week"),
        "summary": roadmap.get("summary", {}),
        "sources": twin_data.get("data_sources", {}),
        "phases": roadmap.get("phases", []),
        "branches": roadmap.get("branch_tracks", []),
    }
    payload_json = json.dumps(payload, ensure_ascii=True).replace("</", "<\\/")

    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  :root {{
    --bg: {colors["bg"]};
    --panel: {colors["panel"]};
    --panel-soft: {colors["panel_soft"]};
    --primary: {colors["primary"]};
    --primary-dark: {colors["primary_dark"]};
    --primary-soft: {colors["primary_soft"]};
    --line: {colors["line"]};
    --border: {colors["border"]};
    --text: {colors["text"]};
    --muted: {colors["muted"]};
    --success: {colors["success"]};
    --warning: {colors["warning"]};
    --danger: {colors["danger"]};
  }}

  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    min-height: 100vh;
    background: var(--bg);
    color: var(--text);
    font-family: "Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, Arial, sans-serif;
  }}
  .shell {{
    max-width: 1180px;
    margin: 0 auto;
    padding: 28px 18px 96px;
  }}
  header {{
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 26px;
    box-shadow: 0 10px 28px rgba(13, 110, 253, 0.06);
  }}
  h1 {{
    margin: 0 0 8px;
    color: var(--primary-dark);
    font-size: clamp(2rem, 4vw, 3.2rem);
    line-height: 1.05;
    letter-spacing: 0;
  }}
  .subtitle {{
    margin: 0;
    color: var(--muted);
    font-size: 1rem;
    line-height: 1.6;
  }}
  .meta {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 10px;
    margin-top: 20px;
  }}
  .meta-item {{
    background: var(--panel-soft);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 12px;
  }}
  .meta-label {{
    color: var(--muted);
    font-size: 0.74rem;
    text-transform: uppercase;
    font-weight: 700;
    margin-bottom: 4px;
  }}
  .meta-value {{
    color: var(--primary-dark);
    font-weight: 800;
    font-size: 0.95rem;
    overflow-wrap: anywhere;
  }}
  .goal-strip {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 12px;
    margin: 18px 0 28px;
  }}
  .goal {{
    border-left: 4px solid var(--primary);
    background: var(--panel);
    border-radius: 8px;
    padding: 14px 16px;
    color: var(--muted);
    min-height: 82px;
    border-top: 1px solid var(--border);
    border-right: 1px solid var(--border);
    border-bottom: 1px solid var(--border);
  }}
  .goal strong {{
    display: block;
    color: var(--primary-dark);
    margin-bottom: 5px;
  }}
  .roadmap {{
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 8px 0 40px;
  }}
  .node {{
    width: min(390px, 100%);
    background: var(--panel);
    border: 1.5px solid var(--border);
    border-radius: 8px;
    padding: 18px;
    text-align: left;
    cursor: pointer;
    position: relative;
    transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
    box-shadow: 0 8px 24px rgba(16, 24, 40, 0.06);
  }}
  .node:hover {{
    transform: translateY(-3px);
    border-color: var(--primary);
    box-shadow: 0 14px 34px rgba(13, 110, 253, 0.13);
  }}
  .node.completed {{
    border-color: rgba(25, 135, 84, 0.55);
    background: {colors["completed_bg"]};
  }}
  .node-head {{
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 10px;
  }}
  .node-index {{
    width: 38px;
    height: 38px;
    border-radius: 8px;
    background: var(--primary-soft);
    color: var(--primary);
    display: grid;
    place-items: center;
    font-weight: 900;
    flex: 0 0 auto;
  }}
  .node.completed .node-index {{
    background: {colors["completed_chip_bg"]};
    color: var(--success);
  }}
  .node h3 {{
    margin: 0;
    color: var(--primary-dark);
    font-size: 1.02rem;
    line-height: 1.35;
  }}
  .node p {{
    margin: 0;
    color: var(--muted);
    font-size: 0.88rem;
    line-height: 1.55;
  }}
  .connector {{
    width: 2px;
    height: 48px;
    border-left: 2px dashed var(--line);
    position: relative;
  }}
  .connector::after {{
    content: "";
    position: absolute;
    bottom: -2px;
    left: -6px;
    width: 0;
    height: 0;
    border-left: 6px solid transparent;
    border-right: 6px solid transparent;
    border-top: 8px solid var(--line);
  }}
  .branch-section {{
    width: 100%;
    max-width: 1040px;
    margin: 6px 0 14px;
  }}
  .branch-label {{
    text-align: center;
    color: var(--primary-dark);
    font-weight: 900;
    margin: 12px 0;
  }}
  .branch-container {{
    display: flex;
    justify-content: center;
    align-items: flex-start;
    gap: 12px;
    flex-wrap: wrap;
    position: relative;
  }}
  .branch-node {{
    width: 188px;
    min-height: 122px;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 14px;
    cursor: pointer;
    transition: border-color 0.2s ease, transform 0.2s ease;
  }}
  .branch-node:hover {{
    transform: translateY(-2px);
    border-color: var(--primary);
  }}
  .branch-node strong {{
    color: var(--primary-dark);
    font-size: 0.9rem;
    display: block;
    margin-bottom: 6px;
  }}
  .branch-node span {{
    color: var(--muted);
    font-size: 0.78rem;
  }}
  .panel-overlay {{
    position: fixed;
    inset: 0;
    background: {colors["overlay"]};
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.25s ease;
    z-index: 99;
  }}
  .panel-overlay.open {{
    opacity: 1;
    pointer-events: auto;
  }}
  .side-panel {{
    position: fixed;
    top: 0;
    right: -510px;
    width: 500px;
    max-width: 100vw;
    height: 100vh;
    background: var(--panel);
    border-left: 1px solid var(--border);
    box-shadow: -18px 0 42px rgba(16, 24, 40, 0.18);
    z-index: 100;
    overflow-y: auto;
    transition: right 0.28s ease;
    padding: 30px 26px 42px;
  }}
  .side-panel.open {{ right: 0; }}
  .close-btn {{
    position: absolute;
    top: 18px;
    right: 18px;
    border: 0;
    background: var(--panel-soft);
    color: var(--muted);
    border-radius: 8px;
    width: 34px;
    height: 34px;
    font-size: 1.25rem;
    cursor: pointer;
  }}
  .tag {{
    display: inline-block;
    color: var(--primary);
    background: var(--primary-soft);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 4px 9px;
    font-size: 0.74rem;
    font-weight: 800;
    margin-bottom: 14px;
  }}
  .panel-title {{
    color: var(--primary-dark);
    margin: 0 44px 8px 0;
    font-size: 1.45rem;
    line-height: 1.28;
  }}
  .panel-desc {{
    color: var(--muted);
    line-height: 1.65;
    margin: 0 0 22px;
  }}
  .section-title {{
    margin: 20px 0 9px;
    color: var(--primary-dark);
    font-weight: 900;
    font-size: 0.9rem;
  }}
  ul {{
    margin: 0;
    padding-left: 18px;
  }}
  li {{
    margin-bottom: 7px;
    color: var(--text);
    line-height: 1.5;
  }}
  .course-row, .link-row {{
    list-style: none;
    margin: 0 0 9px;
    padding: 12px;
    border: 1px solid var(--border);
    border-radius: 8px;
    background: var(--panel-soft);
  }}
  .course-row strong, .link-row strong {{
    display: block;
    color: var(--primary-dark);
    margin-bottom: 3px;
  }}
  .course-row small, .link-row small {{
    color: var(--muted);
    line-height: 1.45;
  }}
  .link-row a {{
    color: var(--primary);
    text-decoration: none;
    font-weight: 800;
  }}
  .why-box {{
    background: var(--panel-soft);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 13px 14px;
    color: var(--text);
    line-height: 1.6;
  }}
  .mark-btn {{
    width: 100%;
    border: 0;
    margin-top: 24px;
    border-radius: 8px;
    background: var(--primary);
    color: white;
    font-weight: 900;
    padding: 14px 16px;
    cursor: pointer;
  }}
  .mark-btn.done {{ background: var(--success); }}
  .source-note {{
    color: var(--muted);
    font-size: 0.78rem;
    text-align: center;
    margin-top: 18px;
  }}
  @media (max-width: 820px) {{
    .meta, .goal-strip {{ grid-template-columns: 1fr; }}
    .node {{ width: 100%; }}
    .shell {{ padding-left: 12px; padding-right: 12px; }}
  }}
</style>
</head>
<body>
<div class="shell">
  <header>
    <h1>Student Digital Twin Roadmap</h1>
    <p class="subtitle" id="subtitle"></p>
    <div class="meta" id="meta"></div>
  </header>

  <div class="goal-strip" id="goalStrip"></div>
  <main class="roadmap" id="roadmap"></main>
  <p class="source-note" id="sourceNote"></p>
</div>

<div class="panel-overlay" id="overlay" onclick="closePanel()"></div>
<aside class="side-panel" id="sidePanel">
  <button class="close-btn" onclick="closePanel()" aria-label="Close">&times;</button>
  <span class="tag" id="panelTag"></span>
  <h2 class="panel-title" id="panelTitle"></h2>
  <p class="panel-desc" id="panelDesc"></p>
  <div id="panelBody"></div>
  <button class="mark-btn" id="markBtn" onclick="markCompleted()">Mark phase as completed</button>
</aside>

<script>
const PAYLOAD = {payload_json};
const DATA = {{}};
const storageKey = "dt-roadmap-" + PAYLOAD.studentId;
let currentId = null;
let completed = new Set(JSON.parse(localStorage.getItem(storageKey) || "[]"));

function escapeHtml(value) {{
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}}

function saveCompleted() {{
  localStorage.setItem(storageKey, JSON.stringify(Array.from(completed)));
}}

function renderMeta() {{
  document.getElementById("subtitle").textContent =
    `${{PAYLOAD.studentName}}'s personalized path to ${{PAYLOAD.careerPath}}. Every phase is generated from the student's input, skill gaps, and the local courses/jobs datasets.`;
  const items = [
    ["Student", PAYLOAD.studentName],
    ["Career Goal", PAYLOAD.careerPath],
    ["Department", PAYLOAD.department],
    ["GPA", PAYLOAD.gpa],
  ];
  document.getElementById("meta").innerHTML = items.map(([label, value]) => `
    <div class="meta-item">
      <div class="meta-label">${{escapeHtml(label)}}</div>
      <div class="meta-value">${{escapeHtml(value)}}</div>
    </div>
  `).join("");

  const summary = PAYLOAD.summary || {{}};
  const goals = [
    ["6-month goal", summary.goal_6_months],
    ["2-year goal", summary.goal_2_years],
    ["Motivation", summary.why_this_career],
  ];
  document.getElementById("goalStrip").innerHTML = goals.map(([label, value]) => `
    <div class="goal"><strong>${{escapeHtml(label)}}</strong>${{escapeHtml(value || "Not specified")}}</div>
  `).join("");

  const sources = PAYLOAD.sources || {{}};
  document.getElementById("sourceNote").textContent =
    `Generated from ${{sources.courses_loaded || 0}} course rows and ${{sources.jobs_loaded || 0}} job rows.`;
}}

function phaseNode(phase, index) {{
  DATA[phase.id] = phase;
  const done = completed.has(phase.id);
  return `
    <div class="node ${{done ? "completed" : ""}}" id="node-${{phase.id}}" onclick="openPanel('${{phase.id}}')" tabindex="0" role="button">
      <div class="node-head">
        <div class="node-index">${{done ? "OK" : String(index + 1).padStart(2, "0")}}</div>
        <div>
          <h3>${{escapeHtml(phase.title)}}</h3>
          <p>${{escapeHtml(phase.subtitle || phase.duration || "")}}</p>
        </div>
      </div>
      <p>${{escapeHtml(phase.summary || phase.description || "")}}</p>
    </div>
  `;
}}

function branchSection(branches) {{
  if (!branches || !branches.length) return "";
  branches.forEach(branch => DATA[branch.id] = branch);
  return `
    <div class="branch-section">
      <div class="branch-label">Career Fit Branches</div>
      <div class="branch-container">
        ${{branches.map(branch => `
          <div class="branch-node" onclick="openPanel('${{branch.id}}')" tabindex="0" role="button">
            <strong>${{escapeHtml(branch.title)}}</strong>
            <span>${{escapeHtml(branch.subtitle || "")}}</span>
          </div>
        `).join("")}}
      </div>
    </div>
  `;
}}

function renderRoadmap() {{
  const phases = PAYLOAD.phases || [];
  const branches = PAYLOAD.branches || [];
  let html = "";
  phases.forEach((phase, index) => {{
    html += phaseNode(phase, index);
    if (index === 0) {{
      html += `<div class="connector"></div>`;
      html += branchSection(branches);
    }}
    if (index < phases.length - 1) html += `<div class="connector"></div>`;
  }});
  document.getElementById("roadmap").innerHTML = html;
}}

function listSection(title, items) {{
  if (!items || !items.length) return "";
  return `
    <div class="section-title">${{escapeHtml(title)}}</div>
    <ul>${{items.map(item => `<li>${{escapeHtml(item)}}</li>`).join("")}}</ul>
  `;
}}

function courseSection(courses) {{
  if (!courses || !courses.length) return "";
  return `
    <div class="section-title">Dataset Courses</div>
    <ul style="padding-left:0">
      ${{courses.map(course => {{
        const skills = course.covers_missing_skills?.length ? course.covers_missing_skills : course.supports_required_skills || [];
        return `
          <li class="course-row">
            <strong>${{escapeHtml(course.course_name || "Course")}}</strong>
            <small>${{escapeHtml(course.provider || "Provider")}} | ${{escapeHtml(course.level || "Level")}} | Match ${{escapeHtml(course.match_percentage || "")}}%</small><br>
            <small>${{escapeHtml(course.reason || "")}}</small>
            ${{skills.length ? `<br><small>Skills: ${{escapeHtml(skills.slice(0, 4).join(", "))}}</small>` : ""}}
          </li>
        `;
      }}).join("")}}
    </ul>
  `;
}}

function linkSection(links) {{
  if (!links || !links.length) return "";
  return `
    <div class="section-title">Dataset Links</div>
    <ul style="padding-left:0">
      ${{links.map(link => `
        <li class="link-row">
          <a href="${{escapeHtml(link.url)}}" target="_blank" rel="noopener noreferrer">${{escapeHtml(link.label || "Open source")}}</a>
          <br><small>${{escapeHtml(link.type || "source")}}</small>
        </li>
      `).join("")}}
    </ul>
  `;
}}

function openPanel(id) {{
  const phase = DATA[id];
  if (!phase) return;
  currentId = id;
  document.getElementById("panelTag").textContent = phase.tag || "Roadmap";
  document.getElementById("panelTitle").textContent = phase.title || "Roadmap phase";
  document.getElementById("panelDesc").textContent = phase.description || phase.summary || "";
  document.getElementById("panelBody").innerHTML = `
    ${{listSection("What to focus on", phase.skills || [])}}
    ${{courseSection(phase.courses || [])}}
    ${{listSection("Portfolio work", phase.projects || [])}}
    ${{listSection("Next actions", phase.actions || [])}}
    ${{phase.why ? `<div class="section-title">Why this matters</div><div class="why-box">${{escapeHtml(phase.why)}}</div>` : ""}}
    ${{linkSection(phase.links || [])}}
  `;
  const btn = document.getElementById("markBtn");
  if (id.startsWith("branch")) {{
    btn.style.display = "none";
  }} else if (completed.has(id)) {{
    btn.style.display = "block";
    btn.textContent = "Completed";
    btn.classList.add("done");
  }} else {{
    btn.style.display = "block";
    btn.textContent = "Mark phase as completed";
    btn.classList.remove("done");
  }}
  document.getElementById("sidePanel").classList.add("open");
  document.getElementById("overlay").classList.add("open");
}}

function closePanel() {{
  document.getElementById("sidePanel").classList.remove("open");
  document.getElementById("overlay").classList.remove("open");
}}

function markCompleted() {{
  if (!currentId) return;
  completed.add(currentId);
  saveCompleted();
  const node = document.getElementById("node-" + currentId);
  if (node) node.classList.add("completed");
  const btn = document.getElementById("markBtn");
  btn.textContent = "Completed";
  btn.classList.add("done");
  renderRoadmap();
}}

renderMeta();
renderRoadmap();
</script>
</body>
</html>
"""

if not IS_EMBEDDED:
    render_compact_header()

if IS_EMBEDDED:
    if tab_name in {"skills", "analytics", "results"}:
        render_skills_readiness()
    else:
        render_roadmap()
else:
    tab_skills, tab_roadmap = st.tabs(
        ["Skills", "Career Roadmap"]
    )
    with tab_skills:
        render_skills_readiness()
    with tab_roadmap:
        render_roadmap()

st.divider()
col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    if st.button("Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

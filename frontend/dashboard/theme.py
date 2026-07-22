import streamlit as st


def _next_theme(current_theme: str) -> str:
    return "dark" if current_theme == "light" else "light"


def init_theme(default_theme: str = "light") -> str:
    if "ui_theme" not in st.session_state:
        st.session_state.ui_theme = default_theme
    return st.session_state.ui_theme


def render_theme_toggle() -> str:
    current = init_theme()
    next_theme = _next_theme(current)
    icon = "🌙" if current == "light" else "☀️"
    label = f"{icon} {next_theme.title()} Theme"

    left, right = st.columns([5, 1.45])
    with left:
        st.markdown("")
    with right:
        if st.button(label, use_container_width=True, key="theme_toggle_top"):
            st.session_state.ui_theme = next_theme
            st.rerun()

    return st.session_state.ui_theme


def apply_theme(default_theme: str = "light", show_toggle: bool = True) -> str:
    query_theme = str(st.query_params.get("theme", "")).lower().strip()
    if query_theme in {"light", "dark"}:
        st.session_state.ui_theme = query_theme
    else:
        init_theme(default_theme=default_theme)

    theme = render_theme_toggle() if show_toggle else st.session_state.ui_theme

    palette = {
        "light": {
            "bg": "#f3f7ff",
            "surface": "#ffffff",
            "surface_soft": "#eef4ff",
            "text": "#17233a",
            "muted": "#5d6b82",
            "primary": "#2a6df4",
            "primary_soft": "#dce8ff",
            "border": "#d5e3ff",
            "shadow": "rgba(33, 74, 163, 0.10)",
        },
        "dark": {
            "bg": "#0f172a",
            "surface": "#111b2e",
            "surface_soft": "#1a2742",
            "text": "#e2ecff",
            "muted": "#9ab0d3",
            "primary": "#66a3ff",
            "primary_soft": "#1f335b",
            "border": "#2e446d",
            "shadow": "rgba(4, 10, 24, 0.40)",
        },
    }[theme]

    st.markdown(
        f"""
        <style>
            :root {{
                --bg: {palette["bg"]};
                --surface: {palette["surface"]};
                --surface-soft: {palette["surface_soft"]};
                --text: {palette["text"]};
                --muted: {palette["muted"]};
                --primary: {palette["primary"]};
                --primary-soft: {palette["primary_soft"]};
                --border: {palette["border"]};
                --shadow: {palette["shadow"]};
            }}

            [data-testid="stAppViewContainer"] {{
                background: radial-gradient(circle at 15% 10%, var(--surface-soft) 0%, var(--bg) 42%, var(--bg) 100%);
                color: var(--text);
            }}

            [data-testid="stSidebar"] {{
                background: var(--surface);
                border-right: 1px solid var(--border);
            }}

            h1, h2, h3, h4, h5, h6, p, span, label {{
                color: var(--text) !important;
            }}

            .dt-card {{
                background: var(--surface);
                border: 1px solid var(--border);
                border-radius: 16px;
                padding: 1rem 1.2rem;
                box-shadow: 0 10px 30px var(--shadow);
            }}

            .dt-hero {{
                background: linear-gradient(120deg, var(--primary-soft) 0%, var(--surface) 70%);
                border: 1px solid var(--border);
                border-radius: 20px;
                padding: 1.8rem 2rem;
                margin-bottom: 1rem;
                box-shadow: 0 14px 34px var(--shadow);
            }}

            .dt-subtle {{
                color: var(--muted) !important;
            }}

            .stMetric {{
                background: var(--surface);
                border: 1px solid var(--border);
                border-radius: 14px;
                padding: 0.75rem;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    return theme

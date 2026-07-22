"""
Digital Twin Student Dashboard entry point.
Routes users to the only valid next screen for their account.
"""
import requests
import streamlit as st

from auth_client import API_BASE_URL, auth_headers, init_auth, render_user_sidebar
from theme import apply_theme


st.set_page_config(
    page_title="Digital Twin | Entry",
    page_icon="DT",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_theme(default_theme="light")
user = init_auth()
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


if not user:
    st.markdown(
        """
        <div class="dt-card" style="max-width:620px;margin:12vh auto;text-align:center;">
            <p class="dt-subtle" style="font-weight:800;text-transform:uppercase;margin-bottom:.35rem;">Student Digital Twin</p>
            <h1 style="margin-top:0;">Login or Register</h1>
        </div>
        """,
        unsafe_allow_html=True,
    )
    left, right = st.columns(2)
    with left:
        if st.button("Login", type="primary", use_container_width=True):
            st.switch_page("pages/0_Login.py")
    with right:
        if st.button("Register", use_container_width=True):
            st.switch_page("pages/0_Register.py")
    st.stop()


current_twin = load_current_twin()
if current_twin:
    st.session_state["student_id"] = current_twin.get("student_id")
    st.switch_page("pages/2_Results.py")

st.switch_page("pages/1_Student_Input_Form.py")

import sys
from pathlib import Path

import requests
import streamlit as st
import streamlit.components.v1 as components

sys.path.append(str(Path(__file__).resolve().parents[1]))
from auth_client import API_BASE_URL, init_auth, set_auth
from theme import apply_theme


st.set_page_config(page_title="Register | Digital Twin", layout="centered")
apply_theme(default_theme="light")

if init_auth():
    st.switch_page("pages/1_Student_Input_Form.py")

st.title("Create Account")

with st.form("register_form"):
    full_name = st.text_input("Full name")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    confirm_password = st.text_input("Confirm password", type="password")
    submitted = st.form_submit_button("Register", type="primary", use_container_width=True)

if submitted:
    try:
        response = requests.post(
            f"{API_BASE_URL}/auth/register",
            json={
                "full_name": full_name,
                "email": email,
                "password": password,
                "confirm_password": confirm_password,
            },
            timeout=10,
        )
        if response.status_code == 200:
            data = response.json()
            set_auth(data["access_token"], data["user"])
            components.html(
                f"""
                <script>
                  document.cookie = "dt_token={data['access_token']}; path=/; max-age=604800; SameSite=Lax";
                  window.parent.location.href = "/?token={data['access_token']}";
                </script>
                """,
                height=0,
            )
            st.stop()
        else:
            st.error(response.json().get("detail", "Registration failed"))
    except requests.RequestException as exc:
        st.error(f"Connection error: {exc}")

if st.button("Back to login", use_container_width=True):
    st.switch_page("pages/0_Login.py")

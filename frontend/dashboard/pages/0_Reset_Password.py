import sys
from pathlib import Path

import requests
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parents[1]))
from auth_client import API_BASE_URL
from theme import apply_theme


st.set_page_config(page_title="Reset Password | Digital Twin", layout="centered")
apply_theme(default_theme="light")

st.title("Reset Password")
token = st.query_params.get("token", "")

with st.form("reset_form"):
    token_value = st.text_input("Reset token", value=token)
    password = st.text_input("New password", type="password")
    confirm_password = st.text_input("Confirm new password", type="password")
    submitted = st.form_submit_button("Reset password", type="primary", use_container_width=True)

if submitted:
    try:
        response = requests.post(
            f"{API_BASE_URL}/auth/reset-password",
            json={"token": token_value, "password": password, "confirm_password": confirm_password},
            timeout=10,
        )
        if response.status_code == 200:
            st.success("Password reset successfully. You can login now.")
            if st.button("Go to login", use_container_width=True):
                st.switch_page("pages/0_Login.py")
        else:
            st.error(response.json().get("detail", "Reset failed"))
    except requests.RequestException as exc:
        st.error(f"Connection error: {exc}")

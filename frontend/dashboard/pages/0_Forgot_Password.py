import sys
from pathlib import Path

import requests
import streamlit as st

sys.path.append(str(Path(__file__).resolve().parents[1]))
from auth_client import API_BASE_URL
from theme import apply_theme


st.set_page_config(page_title="Forgot Password | Digital Twin", layout="centered")
apply_theme(default_theme="light")

st.title("Forgot Password")
st.caption("Enter your email and we will send a secure reset link if the account exists.")

with st.form("forgot_form"):
    email = st.text_input("Email")
    submitted = st.form_submit_button("Send reset link", type="primary", use_container_width=True)

if submitted:
    try:
        response = requests.post(f"{API_BASE_URL}/auth/forgot-password", json={"email": email}, timeout=10)
        if response.status_code == 200:
            st.success(response.json().get("message"))
        else:
            st.error("Could not process the request.")
    except requests.RequestException as exc:
        st.error(f"Connection error: {exc}")

if st.button("Back to login", use_container_width=True):
    st.switch_page("pages/0_Login.py")

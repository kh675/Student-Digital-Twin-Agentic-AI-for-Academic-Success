import os
from typing import Any, Dict, Optional

import requests
import streamlit as st
import streamlit.components.v1 as components


API_BASE_URL = os.environ.get("API_URL", os.environ.get("API_BASE_URL", "http://localhost:8000"))


def _cookie_token() -> Optional[str]:
    context = getattr(st, "context", None)
    cookies = getattr(context, "cookies", None)
    if cookies:
        return cookies.get("dt_token")
    return None


def _set_cookie(token: str) -> None:
    components.html(
        f"""
        <script>
          document.cookie = "dt_token={token}; path=/; max-age=604800; SameSite=Lax";
        </script>
        """,
        height=0,
    )


def _clear_cookie() -> None:
    components.html(
        """
        <script>
          document.cookie = "dt_token=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT; SameSite=Lax";
        </script>
        """,
        height=0,
    )


def auth_headers() -> Dict[str, str]:
    token = get_token()
    return {"Authorization": f"Bearer {token}"} if token else {}


def get_token() -> Optional[str]:
    return st.session_state.get("access_token") or _cookie_token()


def set_auth(token: str, user: Dict[str, Any]) -> None:
    st.session_state["access_token"] = token
    st.session_state["current_user"] = user
    _set_cookie(token)


def clear_auth() -> None:
    st.session_state.pop("access_token", None)
    st.session_state.pop("current_user", None)
    st.session_state.pop("student_id", None)
    _clear_cookie()


def fetch_me() -> Optional[Dict[str, Any]]:
    token = get_token()
    if not token:
        return None
    try:
        response = requests.get(f"{API_BASE_URL}/auth/me", headers={"Authorization": f"Bearer {token}"}, timeout=8)
        if response.status_code == 200:
            user = response.json()
            st.session_state["access_token"] = token
            st.session_state["current_user"] = user
            return user
    except requests.RequestException:
        return None
    clear_auth()
    return None


def init_auth() -> Optional[Dict[str, Any]]:
    query_token = st.query_params.get("token")
    if query_token:
        st.session_state["access_token"] = query_token
        _set_cookie(query_token)
        try:
            del st.query_params["token"]
        except Exception:
            pass
    if st.session_state.get("current_user"):
        return st.session_state["current_user"]
    return fetch_me()


def require_auth() -> Dict[str, Any]:
    user = init_auth()
    if not user:
        st.warning("Please login to continue.")
        st.switch_page("pages/0_Login.py")
        st.stop()
    return user


def render_user_sidebar() -> None:
    user = init_auth()
    with st.sidebar:
        if user:
            st.caption("Signed in as")
            st.write(user.get("full_name") or user.get("email"))
            if st.button("Logout", use_container_width=True):
                try:
                    requests.post(f"{API_BASE_URL}/auth/logout", headers=auth_headers(), timeout=5)
                except requests.RequestException:
                    pass
                st.session_state.pop("access_token", None)
                st.session_state.pop("current_user", None)
                st.session_state.pop("student_id", None)
                components.html(
                    """
                    <script>
                      document.cookie = "dt_token=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT; SameSite=Lax";
                      window.parent.location.href = "/";
                    </script>
                    """,
                    height=0,
                )
                st.stop()
        else:
            if st.button("Login", use_container_width=True):
                st.switch_page("pages/0_Login.py")
            if st.button("Register", use_container_width=True):
                st.switch_page("pages/0_Register.py")

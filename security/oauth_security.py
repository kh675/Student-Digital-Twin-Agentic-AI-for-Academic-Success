import os
from datetime import datetime, timedelta
from typing import Optional
from urllib.parse import quote, urlparse

from fastapi import HTTPException
from fastapi.responses import RedirectResponse

from security.session_security import ALGORITHM, JWTError, decode_access_token, get_secret_key, jwt


def safe_frontend_callback(frontend_callback: Optional[str]) -> Optional[str]:
    if not frontend_callback:
        return None
    parsed = urlparse(frontend_callback)
    allowed_hosts = {"localhost", "127.0.0.1"}
    extra_hosts = {
        host.strip()
        for host in os.environ.get("ALLOWED_FRONTEND_HOSTS", "").split(",")
        if host.strip()
    }
    allowed_hosts.update(extra_hosts)
    if parsed.scheme not in {"http", "https"} or parsed.hostname not in allowed_hosts:
        return None
    return frontend_callback


def google_state(frontend_callback: Optional[str]) -> str:
    payload = {
        "kind": "google_oauth_state",
        "frontend_callback": frontend_callback,
        "exp": datetime.utcnow() + timedelta(minutes=10),
    }
    return jwt.encode(payload, get_secret_key(), algorithm=ALGORITHM)


def callback_from_state(state: Optional[str]) -> Optional[str]:
    if not state:
        return None
    try:
        payload = decode_access_token(state)
        if payload.get("kind") != "google_oauth_state":
            return None
        return safe_frontend_callback(payload.get("frontend_callback"))
    except JWTError:
        return None


def oauth_error(callback: Optional[str], message: str):
    if callback:
        return RedirectResponse(f"{callback}?error={quote(message)}")
    raise HTTPException(status_code=400, detail=message)

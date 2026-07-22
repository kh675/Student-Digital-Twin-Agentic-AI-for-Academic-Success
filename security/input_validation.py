import html
import re

from fastapi import HTTPException


def normalize_email(email: str) -> str:
    return email.strip().lower()


def validate_full_name(name: str) -> str:
    cleaned = " ".join((name or "").strip().split())
    if len(cleaned) < 2 or len(cleaned) > 255:
        raise HTTPException(status_code=400, detail="Full name must be between 2 and 255 characters")
    return cleaned


def validate_verification_code(code: str) -> str:
    cleaned = (code or "").strip()
    if not re.fullmatch(r"\d{6}", cleaned):
        raise HTTPException(status_code=400, detail="Verification code is invalid or expired")
    return cleaned


def sanitize_display(value: str) -> str:
    return html.escape(value or "", quote=True)

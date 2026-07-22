import re
from typing import Optional

import bcrypt
from fastapi import HTTPException

WEAK_PASSWORD_MESSAGE = (
    "Password must be at least 8 characters and include uppercase, lowercase, number, and special character."
)


def validate_strong_password(password: str, confirm_password: Optional[str] = None) -> None:
    if confirm_password is not None and password != confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match")
    if not password or len(password) < 8:
        raise HTTPException(status_code=400, detail=WEAK_PASSWORD_MESSAGE)
    checks = [
        re.search(r"[A-Z]", password),
        re.search(r"[a-z]", password),
        re.search(r"\d", password),
        re.search(r"[^A-Za-z0-9]", password),
    ]
    if not all(checks):
        raise HTTPException(status_code=400, detail=WEAK_PASSWORD_MESSAGE)


def hash_secret(secret: str) -> str:
    return bcrypt.hashpw(secret.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_secret(plain_secret: str, secret_hash: Optional[str]) -> bool:
    if not secret_hash:
        return False
    try:
        return bcrypt.checkpw(plain_secret.encode("utf-8"), secret_hash.encode("utf-8"))
    except ValueError:
        return False

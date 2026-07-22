import os
from datetime import datetime, timedelta
from typing import Optional

from backend.api.config.env import load_env_file

load_env_file()

try:
    from jose import JWTError, jwt
except ImportError:
    import jwt
    from jwt import PyJWTError as JWTError

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.environ.get("JWT_EXPIRE_MINUTES", str(60 * 24 * 7)))


def get_secret_key() -> str:
    secret = os.environ.get("SESSION_SECRET") or os.environ.get("SECRET_KEY") or os.environ.get("JWT_SECRET_KEY")
    if not secret:
        raise RuntimeError("SESSION_SECRET or SECRET_KEY must be configured in .env")
    if len(secret) < 32:
        raise RuntimeError("SESSION_SECRET or SECRET_KEY must be at least 32 characters long")
    return secret


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode = data.copy()
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, get_secret_key(), algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, get_secret_key(), algorithms=[ALGORITHM])

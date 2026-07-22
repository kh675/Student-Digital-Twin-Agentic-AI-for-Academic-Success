import os
import secrets
from datetime import datetime, timedelta
from typing import Optional
from urllib.parse import urlencode

import requests
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from sqlalchemy import or_
from sqlalchemy.orm import Session

from backend.api.db.database import get_db
from backend.api.db.models import PasswordResetToken, User
from backend.api.dependencies.auth import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    create_access_token,
    get_current_active_user,
)
from backend.api.config.env import load_env_file
from security.email_verification_security import (
    create_email_verification_code,
    send_email,
    verify_email_code,
)
from security.input_validation import normalize_email, validate_full_name, validate_verification_code
from security.oauth_security import callback_from_state, google_state, oauth_error, safe_frontend_callback
from security.password_security import hash_secret, validate_strong_password, verify_secret
from security.rate_limiter import (
    FORGOT_PASSWORD_RULE,
    LOGIN_RULE,
    RESEND_RULE,
    VERIFY_RULE,
    rate_limit,
)

load_env_file()

router = APIRouter(prefix="/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    confirm_password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    password: str
    confirm_password: str


class VerifyEmailRequest(BaseModel):
    email: EmailStr
    code: str


class ResendVerificationRequest(BaseModel):
    email: EmailStr


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str] = None
    auth_provider: str
    profile_picture: Optional[str] = None
    role: str
    is_active: bool
    email_verified: bool

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class RegisterResponse(BaseModel):
    requires_verification: bool = True
    email: EmailStr
    message: str


def _token_for_user(user: User) -> str:
    return create_access_token(
        data={"sub": user.email, "uid": user.id, "role": user.role},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )


def _token_response(user: User) -> TokenResponse:
    return TokenResponse(access_token=_token_for_user(user), user=user)


@router.post("/register", response_model=RegisterResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    validate_strong_password(payload.password, payload.confirm_password)
    email = normalize_email(payload.email)
    full_name = validate_full_name(payload.full_name)
    user = db.query(User).filter(User.email == email).first()
    if user:
        if user.google_sub and not user.password_hash:
            raise HTTPException(
                status_code=409,
                detail="This email is already registered with Google. Please use Sign in with Google.",
            )
        if user.email_verified:
            raise HTTPException(status_code=400, detail="Email already registered")

        user.full_name = full_name
        user.password_hash = hash_secret(payload.password)
        user.auth_provider = "email"
    else:
        user = User(
            email=email,
            full_name=full_name,
            password_hash=hash_secret(payload.password),
            auth_provider="email",
            email_verified=False,
        )
        db.add(user)
        db.flush()

    create_email_verification_code(db, user)
    db.commit()
    return RegisterResponse(
        email=email,
        message="Verification code sent. Please verify your email to activate the account.",
    )


@router.post("/login", response_model=TokenResponse)
def login_json(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    email = normalize_email(payload.email)
    rate_limit(request, "login", email, LOGIN_RULE)
    user = db.query(User).filter(User.email == email).first()
    if user and user.google_sub and not user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    if not user or not verify_secret(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    if not user.email_verified:
        create_email_verification_code(db, user)
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email is not verified. A new verification code has been sent.",
        )
    user.last_login = datetime.utcnow()
    db.commit()
    db.refresh(user)
    return _token_response(user)


@router.post("/token", response_model=TokenResponse)
def login_form(request: Request, form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    payload = LoginRequest(email=form_data.username, password=form_data.password)
    return login_json(payload, request, db)


@router.post("/logout")
def logout():
    return {"status": "ok"}


@router.post("/verify-email", response_model=TokenResponse)
def verify_email(payload: VerifyEmailRequest, request: Request, db: Session = Depends(get_db)):
    email = normalize_email(payload.email)
    code = validate_verification_code(payload.code)
    rate_limit(request, "verify-email", email, VERIFY_RULE)
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid verification code")
    if user.email_verified:
        user.last_login = datetime.utcnow()
        db.commit()
        db.refresh(user)
        return _token_response(user)

    verify_email_code(db, user, code)
    user.email_verified = True
    user.last_login = datetime.utcnow()
    db.commit()
    db.refresh(user)
    return _token_response(user)


@router.post("/resend-verification")
def resend_verification(payload: ResendVerificationRequest, request: Request, db: Session = Depends(get_db)):
    email = normalize_email(payload.email)
    rate_limit(request, "resend-verification", email, RESEND_RULE)
    user = db.query(User).filter(User.email == email).first()
    if user and not user.email_verified:
        create_email_verification_code(db, user)
        db.commit()
    return {"message": "If that account needs verification, a new code has been sent."}


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_active_user)):
    return current_user


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, request: Request, db: Session = Depends(get_db)):
    email = normalize_email(payload.email)
    rate_limit(request, "forgot-password", email, FORGOT_PASSWORD_RULE)
    user = db.query(User).filter(User.email == email).first()
    if user:
        token = secrets.token_urlsafe(40)
        reset = PasswordResetToken(
            user_id=user.id,
            token=token,
            expires_at=datetime.utcnow() + timedelta(minutes=30),
        )
        db.add(reset)
        db.commit()
        frontend_base = os.environ.get("PASSWORD_RESET_BASE_URL") or os.environ.get("FRONTEND_BASE_URL", "http://localhost:8501")
        if frontend_base.rstrip("/").endswith("/Auth/GoogleCallback"):
            frontend_base = frontend_base.rsplit("/Auth/GoogleCallback", 1)[0]
        reset_path = "/Auth/ResetPassword" if "localhost:5000" in frontend_base else "/Reset_Password"
        reset_url = f"{frontend_base.rstrip('/')}{reset_path}?token={token}"
        send_email(
            user.email,
            "Student Digital Twin password reset",
            f"Use this link to reset your password. It expires in 30 minutes:\n\n{reset_url}",
        )
    return {"message": "If that email exists, a password reset link has been generated."}


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    validate_strong_password(payload.password, payload.confirm_password)
    reset = db.query(PasswordResetToken).filter(PasswordResetToken.token == payload.token).first()
    if not reset or reset.used or reset.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")

    user = db.query(User).filter(User.id == reset.user_id).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid reset token")

    user.password_hash = hash_secret(payload.password)
    user.auth_provider = "email" if not user.google_sub else user.auth_provider
    reset.used = True
    db.commit()
    return {"message": "Password reset successfully"}


@router.get("/google/login")
def google_login(frontend_callback: Optional[str] = None):
    client_id = os.environ.get("GOOGLE_CLIENT_ID")
    redirect_uri = os.environ.get("GOOGLE_REDIRECT_URI", "http://localhost:8000/auth/google/callback")
    safe_callback = safe_frontend_callback(frontend_callback)
    if not client_id:
        return oauth_error(safe_callback, "Google OAuth is not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET.")
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "access_type": "offline",
        "prompt": "select_account",
        "state": google_state(safe_callback),
    }
    return RedirectResponse(f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}")


@router.get("/google/callback")
def google_callback(
    code: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    error: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    frontend_callback = callback_from_state(state)
    if error:
        return oauth_error(frontend_callback, f"Google login failed: {error}")
    if not code:
        return oauth_error(frontend_callback, "Google login failed: missing authorization code")

    client_id = os.environ.get("GOOGLE_CLIENT_ID")
    client_secret = os.environ.get("GOOGLE_CLIENT_SECRET")
    redirect_uri = os.environ.get("GOOGLE_REDIRECT_URI", "http://localhost:8000/auth/google/callback")
    if not client_id or not client_secret:
        return oauth_error(frontend_callback, "Google OAuth is not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET.")

    token_resp = requests.post(
        "https://oauth2.googleapis.com/token",
        data={
            "code": code,
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
        },
        timeout=15,
    )
    if token_resp.status_code != 200:
        return oauth_error(frontend_callback, "Google token exchange failed. Check GOOGLE_REDIRECT_URI in Google Cloud.")

    access_token = token_resp.json().get("access_token")
    profile_resp = requests.get(
        "https://www.googleapis.com/oauth2/v3/userinfo",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=15,
    )
    if profile_resp.status_code != 200:
        return oauth_error(frontend_callback, "Could not read Google profile")

    profile = profile_resp.json()
    email = profile.get("email", "").lower()
    google_sub = profile.get("sub")
    if not email or not google_sub:
        return oauth_error(frontend_callback, "Google profile is missing email or subject")
    if profile.get("email_verified") is False:
        return oauth_error(frontend_callback, "Google account email is not verified")
    email = normalize_email(email)

    user = db.query(User).filter(or_(User.google_sub == google_sub, User.email == email)).first()
    if user:
        if not user.google_sub:
            user.google_sub = google_sub
        user.full_name = user.full_name or profile.get("name")
        user.profile_picture = profile.get("picture")
        user.auth_provider = "google" if not user.password_hash else user.auth_provider
        user.email_verified = True
        user.last_login = datetime.utcnow()
    else:
        user = User(
            email=email,
            full_name=profile.get("name"),
            google_sub=google_sub,
            auth_provider="google",
            profile_picture=profile.get("picture"),
            email_verified=True,
            last_login=datetime.utcnow(),
        )
        db.add(user)
    db.commit()
    db.refresh(user)

    frontend_base = frontend_callback or os.environ.get("FRONTEND_BASE_URL", "http://localhost:8501")
    token = _token_for_user(user)
    if frontend_base.rstrip("/").endswith("/Auth/GoogleCallback"):
        return RedirectResponse(f"{frontend_base}?token={token}")
    return RedirectResponse(f"{frontend_base}/?token={token}")

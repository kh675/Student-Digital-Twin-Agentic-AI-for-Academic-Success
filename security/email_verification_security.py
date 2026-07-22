import os
import secrets
import smtplib
from datetime import datetime, timedelta
from email.message import EmailMessage

from fastapi import HTTPException
from sqlalchemy.orm import Session

from backend.api.db.models import EmailVerificationCode, User
from security.password_security import hash_secret, verify_secret


def generate_verification_code() -> str:
    return f"{secrets.randbelow(1_000_000):06d}"


def smtp_settings() -> tuple[str | None, int, str | None, str | None, str | None]:
    brevo_user = os.environ.get("BREVO_SMTP_LOGIN")
    brevo_key = os.environ.get("BREVO_SMTP_KEY")
    host = os.environ.get("SMTP_HOST") or ("smtp-relay.brevo.com" if brevo_user and brevo_key else None)
    port = int(os.environ.get("SMTP_PORT", "587"))
    username = os.environ.get("SMTP_USERNAME") or brevo_user
    password = os.environ.get("SMTP_PASSWORD") or brevo_key
    sender = os.environ.get("EMAIL_FROM") or username
    return host, port, username, password, sender


def send_email(to_email: str, subject: str, body: str) -> None:
    host, port, username, password, sender = smtp_settings()
    if not all([host, username, password, sender]):
        raise HTTPException(
            status_code=500,
            detail="Email delivery is not configured. Add Brevo SMTP settings to .env.",
        )

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender
    message["To"] = to_email
    message.set_content(body)

    with smtplib.SMTP(host, port, timeout=20) as smtp:
        smtp.starttls()
        smtp.login(username, password)
        smtp.send_message(message)


def send_verification_code(email: str, code: str) -> None:
    send_email(
        email,
        "Student Digital Twin verification code",
        (
            "Your Student Digital Twin verification code is:\n\n"
            f"{code}\n\n"
            "This code expires in 10 minutes."
        ),
    )


def create_email_verification_code(db: Session, user: User) -> None:
    db.query(EmailVerificationCode).filter(
        EmailVerificationCode.user_id == user.id,
        EmailVerificationCode.used.is_(False),
    ).update({"used": True})
    code = generate_verification_code()
    db.add(
        EmailVerificationCode(
            user_id=user.id,
            code_hash=hash_secret(code),
            expires_at=datetime.utcnow() + timedelta(minutes=10),
        )
    )
    send_verification_code(user.email, code)


def verify_email_code(db: Session, user: User, code: str) -> None:
    code_row = (
        db.query(EmailVerificationCode)
        .filter(EmailVerificationCode.user_id == user.id, EmailVerificationCode.used.is_(False))
        .order_by(EmailVerificationCode.created_at.desc())
        .first()
    )
    if not code_row or code_row.expires_at < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Verification code is invalid or expired")
    if code_row.attempts >= 5:
        code_row.used = True
        db.commit()
        raise HTTPException(status_code=400, detail="Too many attempts. Please request a new code.")
    if not verify_secret(code, code_row.code_hash):
        code_row.attempts += 1
        db.commit()
        raise HTTPException(status_code=400, detail="Verification code is invalid or expired")

    db.query(EmailVerificationCode).filter(EmailVerificationCode.user_id == user.id).delete()

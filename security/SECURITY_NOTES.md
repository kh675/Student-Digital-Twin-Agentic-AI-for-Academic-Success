# Security Notes

This project keeps security-related backend helpers in the `security/` folder and keeps secrets in `.env`.

## Security Features Added

- Centralized password hashing and password strength validation.
- Email normalization and verification-code validation.
- Brevo/SMTP-backed email verification codes.
- In-memory rate limiting for login, verification attempts, resend-code requests, and forgot-password requests.
- Safer Google OAuth state validation and frontend callback allow-listing.
- JWT session helpers using `SESSION_SECRET` or `SECRET_KEY` from `.env`.
- Restricted CORS origins instead of wildcard `"*"`.
- Cleaner server error handling so stack traces are not returned to users.
- `.env` and `.postgres/` are ignored by git.

## Where Features Are Implemented

- `security/password_security.py`: bcrypt hashing, password verification, strong password validation.
- `security/rate_limiter.py`: simple in-memory rate limiter for local/university deployment.
- `security/input_validation.py`: email normalization, name validation, 6-digit code validation, output sanitization helper.
- `security/session_security.py`: JWT signing/decoding and session secret loading from `.env`.
- `security/email_verification_security.py`: random 6-digit codes, bcrypt-hashed code storage, Brevo/SMTP delivery, expiration checks.
- `security/oauth_security.py`: Google OAuth callback allow-listing and signed OAuth state.
- `backend/api/routers/auth.py`: auth routes, user linking, login/register/verification/reset flows.
- `backend/api/main.py`: restricted CORS, generic error handler, and lightweight database safety migrations.

## Password Hashing

User passwords are never stored in plain text. Passwords are hashed with bcrypt in `security/password_security.py` before saving to `users.password_hash`.

`password_hash` is not included in API response models.

## Strong Password Validation

Email/password registration and password reset require:

- Minimum 8 characters
- At least one uppercase letter
- At least one lowercase letter
- At least one number
- At least one special character

Weak passwords return:

```text
Password must be at least 8 characters and include uppercase, lowercase, number, and special character.
```

Validation is enforced in the backend.

## Email Verification Code Security

- Codes are random 6-digit values.
- Codes expire after 10 minutes.
- Codes are stored as bcrypt hashes in `email_verification_codes`.
- Codes are deleted after successful verification.
- Email/password login is blocked until `users.email_verified=true`.
- Verification attempts are limited.
- Resend-code requests are rate limited.
- Codes are sent by Brevo/SMTP and are not printed in server logs.

## Database Safety

- `users.email` is unique.
- `users.google_sub` is unique when present.
- `users.password_hash` is nullable for Google-only users.
- `users.google_sub` is nullable for email/password users.
- `users.email_verified` controls whether email/password login is allowed.
- Verification codes are stored in `email_verification_codes` as hashes, not plain text.

## Login Rate Limiting

`security/rate_limiter.py` limits repeated login attempts by IP and normalized email.

Current defaults:

- Login: 5 attempts per 15 minutes.
- Verify code: 5 attempts per 10 minutes.
- Resend verification: 3 requests per 10 minutes.
- Forgot password: 3 requests per 15 minutes.

For a larger production deployment, replace the in-memory limiter with Redis or a gateway-level rate limiter.

## Google OAuth Protection

- Google OAuth is completed on the backend.
- The backend exchanges the authorization code with Google.
- The backend requests Google user info and requires email/sub data.
- Google users are marked `email_verified=true`.
- `GOOGLE_CLIENT_SECRET` is only read from `.env` and is never exposed to the frontend.
- OAuth state is signed with the app session secret.
- Frontend callbacks are allowed only for configured hosts.
- If Google returns an email that already exists, the existing user is linked instead of creating a duplicate account.

## Session Protection

- JWTs are signed using `SESSION_SECRET` or `SECRET_KEY` from `.env`.
- Secrets must be at least 32 characters.
- JWT expiration is controlled by `JWT_EXPIRE_MINUTES`.
- MVC cookies are `HttpOnly` and `SameSite=Lax`.
- Local development keeps `Secure=false` for `http://localhost`.
- For production HTTPS, set `CookieSettings:Secure=true`.

## Required Environment Variables

Required:

```env
DATABASE_URL=
SECRET_KEY=
SESSION_SECRET=
JWT_EXPIRE_MINUTES=
ALLOWED_ORIGINS=
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GOOGLE_REDIRECT_URI=
BREVO_SMTP_LOGIN=
BREVO_SMTP_KEY=
EMAIL_FROM=
```

Recommended:

```env
PASSWORD_RESET_BASE_URL=
FRONTEND_BASE_URL=
SMTP_PORT=587
POSTGRES_PASSWORD=
```

## Before Deployment Checklist

- Use HTTPS.
- Add production domain to Google OAuth Authorized JavaScript origins.
- Add production callback URL to Google OAuth Authorized redirect URIs.
- Set production CORS origins.
- Use a production database.
- Keep `.env` private.
- Rotate any exposed secrets.
- Set strong `SESSION_SECRET`.
- Check Brevo sender/domain verification.
- Do not commit secrets to GitHub.
- Set MVC cookie `Secure=true` for HTTPS.
- Replace in-memory rate limiting with Redis or managed gateway rate limiting if deployed with multiple app instances.

# Security Test Checklist

Use this checklist after each authentication or deployment change.

## Email/Password Registration

- Register with weak password such as `password`.
  Expected: backend rejects it with the strong-password message.
- Register with strong password such as `StrongPass123!`.
  Expected: account is created but login is not active until email verification.
- Register with duplicate email.
  Expected: app shows `Email already registered`.
- Register with an email already used by a Google-only account.
  Expected: app asks the user to use Google sign-in and does not create a duplicate account.

## Email Verification

- Login before email verification.
  Expected: login is blocked and a verification code is sent.
- Enter wrong verification code.
  Expected: generic invalid/expired code message.
- Enter expired verification code.
  Expected: generic invalid/expired code message.
- Enter correct verification code.
  Expected: account becomes verified and user is logged in.
- Resend verification code too many times.
  Expected: rate limit message.
- Try too many wrong verification codes.
  Expected: rate limit or too-many-attempts message.

## Login Protection

- Try failed login attempts too many times for the same email/IP.
  Expected: rate limit message.
- Try wrong password for existing email.
  Expected: generic `Invalid email or password`.
- Try a random email.
  Expected: generic `Invalid email or password`.

## Google OAuth

- Google login with new email.
  Expected: new user is created with `email_verified=true`.
- Google login with existing normal email.
  Expected: existing user is linked via `google_sub`, no duplicate user.
- Confirm `GOOGLE_CLIENT_SECRET` is not visible in browser source, network frontend payloads, or logs.

## Session Behavior

- Logout clears session.
  Expected: protected pages redirect to login.
- Refresh page while logged in.
  Expected: user remains logged in until JWT expires or logout.
- Try protected route while logged out.
  Expected: redirect to login.

## Secrets And Logs

- Confirm `.env` is ignored by git.
  Expected: `.gitignore` contains `.env`.
- Confirm `.postgres/` is ignored by git.
  Expected: `.gitignore` contains `.postgres/`.
- Confirm verification codes do not appear in backend logs.
- Confirm passwords, password hashes, JWTs, Google secrets, and Brevo keys do not appear in logs.
- Confirm frontend HTML/JS does not contain `.env` secrets.

## CORS

- Call API from `http://localhost:5000`.
  Expected: allowed.
- Call API from an unlisted origin.
  Expected: blocked by CORS.

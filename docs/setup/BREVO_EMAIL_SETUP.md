# Brevo Email Verification Setup

The app can send real registration verification codes through Brevo SMTP.

## 1. Create Brevo SMTP Key

In Brevo:

- Go to **Transactional**.
- Open **SMTP & API**.
- Copy your SMTP login.
- Generate or copy an SMTP key.

Brevo SMTP settings:

```text
SMTP server: smtp-relay.brevo.com
Port: 587
Password: your SMTP key
```

## 2. Update `.env`

In the project root `.env`, fill:

```env
BREVO_SMTP_LOGIN=your_brevo_smtp_login
BREVO_SMTP_KEY=your_brevo_smtp_key
EMAIL_FROM=your_verified_sender@example.com
SMTP_PORT=587
REQUIRE_REAL_EMAIL_DELIVERY=true
```

`EMAIL_FROM` must be a sender authorized in Brevo.

## 3. Test Sending

Run:

```powershell
.\TEST_BREVO_EMAIL.bat your-email@example.com
```

You should receive code:

```text
123456
```

## 4. Restart The App

After editing `.env`, restart:

```powershell
.\RUN_FULL_STACK.bat
```

## What This Verifies

The system verifies that the user controls a working email inbox because the account is not activated until the correct code is entered. It cannot safely prove an inbox exists before sending; delivery plus correct code entry is the reliable verification step.

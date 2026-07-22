# Google OAuth Setup

Google login is wired through the FastAPI backend and returns the JWT to the MVC frontend.

## 1. Create OAuth Credentials

In Google Cloud Console:

- Create or open a project.
- Configure the OAuth consent screen.
- Create an OAuth Client ID for a Web application.
- Add this Authorized redirect URI:

```text
http://localhost:8000/auth/google/callback
```

## 2. Add `.env`

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://postgres:replace_with_database_password@127.0.0.1:5432/student_digital_twin_db
SECRET_KEY=replace_with_a_long_random_secret_at_least_32_chars
SESSION_SECRET=replace_with_a_different_long_random_secret_at_least_32_chars
JWT_EXPIRE_MINUTES=10080
FRONTEND_BASE_URL=http://localhost:5000/Auth/GoogleCallback
PASSWORD_RESET_BASE_URL=http://localhost:5000
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback
```

## Email Verification Codes

Email/password registration now requires a verification code before login. Configure Brevo/SMTP so codes are delivered by email; codes are not printed to logs.

For production, configure SMTP in `.env`:

```env
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USERNAME=your_smtp_username
SMTP_PASSWORD=your_smtp_password
EMAIL_FROM=no-reply@example.com
```

## 3. Restart

Restart the backend after changing `.env`:

```powershell
.\RUN_FULL_STACK.bat
```

When configured correctly, the MVC button `Sign in with Google` redirects to Google and then returns to:

```text
http://localhost:5000/Auth/GoogleCallback
```

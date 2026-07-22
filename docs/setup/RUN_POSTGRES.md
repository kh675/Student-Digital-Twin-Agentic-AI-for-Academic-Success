# Local PostgreSQL Setup

The backend now requires PostgreSQL. It will not use `digitaltwin.db`.

## Option 1: Docker

Install Docker Desktop, then run:

```powershell
docker compose up --build
```

This starts:

- FastAPI backend on `http://localhost:8000`
- Streamlit frontend on `http://localhost:8501`
- PostgreSQL on `localhost:5432`

## Option 1A: Portable PostgreSQL For This Project

If you do not have Docker or a PostgreSQL installer, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup_portable_postgres.ps1
```

Then start the backend with:

```powershell
.\START_BACKEND.bat
```

The portable server is stored under `.postgres/` and uses:

```text
DATABASE_URL=postgresql://postgres:<your_postgres_password>@127.0.0.1:5432/student_digital_twin_db
```

## Option 2: Local PostgreSQL

Install PostgreSQL locally, create a database named `student_digital_twin_db`, then set:

```powershell
$env:DATABASE_URL="postgresql://postgres:<your_postgres_password>@127.0.0.1:5432/student_digital_twin_db"
$env:SECRET_KEY="replace_with_a_long_random_secret_at_least_32_chars"
$env:SESSION_SECRET="replace_with_a_different_long_random_secret_at_least_32_chars"
$env:JWT_EXPIRE_MINUTES="10080"
```

Then run:

```powershell
.\.venv\Scripts\uvicorn.exe backend.api.main:app --reload --host 0.0.0.0 --port 8000
```

The app creates the required tables automatically on startup.

## Windows Preflight Check

Run this before starting the backend:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\check_postgres.ps1
```

It checks whether PostgreSQL is reachable, tries Docker if available, then tries to start an installed PostgreSQL Windows service.

## Google OAuth

Set these only when you are ready to test Google login:

```powershell
$env:GOOGLE_CLIENT_ID="your_google_client_id"
$env:GOOGLE_CLIENT_SECRET="your_google_client_secret"
$env:GOOGLE_REDIRECT_URI="http://localhost:8000/auth/google/callback"
$env:FRONTEND_BASE_URL="http://localhost:5000/Auth/GoogleCallback"
```

For the MVC frontend on `localhost:5000`, use the full setup in `GOOGLE_OAUTH_SETUP.md` in this folder.

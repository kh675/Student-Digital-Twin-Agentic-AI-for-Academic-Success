@echo off
cd /d "%~dp0"

set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"
if not exist "%PYTHON_EXE%" (
    echo [ERROR] Python virtual environment not found at .venv.
    pause
    exit /b 1
)

powershell -ExecutionPolicy Bypass -File "%~dp0scripts\setup_portable_postgres.ps1"
if errorlevel 1 (
    echo.
    echo [ERROR] Could not start local PostgreSQL.
    pause
    exit /b 1
)

"%PYTHON_EXE%" -m uvicorn backend.api.main:app --reload --host 127.0.0.1 --port 8000

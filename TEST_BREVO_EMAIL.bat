@echo off
cd /d "%~dp0"

set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"
if not exist "%PYTHON_EXE%" (
    echo [ERROR] Python virtual environment not found at .venv.
    pause
    exit /b 1
)

if "%~1"=="" (
    echo Usage:
    echo   TEST_BREVO_EMAIL.bat your-email@example.com
    pause
    exit /b 2
)

"%PYTHON_EXE%" "%~dp0scripts\send_test_verification_email.py" "%~1"
pause

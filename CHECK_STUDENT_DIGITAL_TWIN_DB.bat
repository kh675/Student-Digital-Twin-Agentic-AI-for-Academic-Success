@echo off
cd /d "%~dp0"

powershell -ExecutionPolicy Bypass -File "%~dp0scripts\check_student_digital_twin_db.ps1"
if errorlevel 1 (
    pause
    exit /b 1
)
echo.
pause

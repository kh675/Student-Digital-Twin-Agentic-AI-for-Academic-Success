@echo off
cd /d "%~dp0"

powershell -ExecutionPolicy Bypass -File "%~dp0scripts\setup_portable_postgres.ps1"
if errorlevel 1 (
    echo.
    echo Failed to start or verify PostgreSQL.
    pause
    exit /b 1
)

set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"
if not exist "%PYTHON_EXE%" set "PYTHON_EXE=python"

"%PYTHON_EXE%" "%~dp0scripts\export_database_records_viewer.py"
if errorlevel 1 (
    echo.
    echo Failed to generate DATABASE_RECORDS_VIEWER.html.
    pause
    exit /b 1
)

start "" "%~dp0DATABASE_RECORDS_VIEWER.html"

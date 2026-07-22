@echo off
set "DOTNET_CLI_TELEMETRY_OPTOUT=1"
cd /d "%~dp0"

set "PYTHON_EXE=%~dp0.venv\Scripts\python.exe"
set "MVC_DIR=%~dp0frontend\\mvc\\DigitalTwinMVC\\WebApplication1"

if not exist "%PYTHON_EXE%" (
    echo [ERROR] Python virtual environment not found at .venv.
    pause
    exit /b 1
)

echo ===================================================
echo [1/5] Checking PostgreSQL...
echo ===================================================
powershell -ExecutionPolicy Bypass -File "%~dp0scripts\setup_portable_postgres.ps1"
if errorlevel 1 (
    echo.
    echo [ERROR] PostgreSQL is required before the backend can start.
    echo See docs\setup\RUN_POSTGRES.md for setup steps.
    pause
    exit /b 1
)

echo.
echo ===================================================
echo [2/5] Cleaning up existing services...
echo ===================================================
REM Cleanup skipped to prevent hangs

echo.
echo [3/5] Starting AI Brain (Python API)...
start "AI Brain" cmd /k ""%PYTHON_EXE%" -m uvicorn backend.api.main:app --host 127.0.0.1 --port 8000"

echo Waiting for API to initialize...
:check_api
ping 127.0.0.1 -n 2 >nul
powershell -Command "try { $r = Invoke-WebRequest -Uri http://127.0.0.1:8000/health -UseBasicParsing; if ($r.StatusCode -eq 200) { exit 0 } else { exit 1 } } catch { exit 1 }" >nul 2>&1
if errorlevel 1 (
    echo   Still waiting for API...
    goto check_api
)
echo [OK] API is ready.

echo [4/5] Starting Visual Dashboard (Streamlit)...
start "Visual Dashboard" cmd /k ""%PYTHON_EXE%" -m streamlit run frontend/dashboard/app.py --server.port 8501 --server.address 127.0.0.1 --server.headless true"

echo [5/5] Starting Student Portal (ASP.NET MVC)...
start "Student Portal" cmd /k "cd /d "%MVC_DIR%" && dotnet run --urls=http://localhost:5000"

echo.
echo ==================================================
echo   SYSTEM LAUNCHED!
echo ==================================================
echo.
echo   1. Student Portal: http://localhost:5000/Student/Index
echo   2. AI Dashboard:   http://localhost:8501
echo.
echo   Waiting 10 seconds for MVC to warm up...
ping 127.0.0.1 -n 11 >nul

start http://localhost:5000/Student/Index
exit

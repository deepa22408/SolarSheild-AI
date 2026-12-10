@echo off
setlocal enabledelayedexpansion
title SolarShield AI 2.0 Launcher

cd /d "%~dp0"
echo ============================================================
echo   SolarShield AI 2.0 - Local Launcher
echo ============================================================

set "PYTHON_CMD="

:: 1. Prefer installed Python 3.12 if available
if exist "%LocalAppData%\Programs\Python\Python312\python.exe" (
    set "PYTHON_CMD=%LocalAppData%\Programs\Python\Python312\python.exe"
)
if not defined PYTHON_CMD if exist "C:\Python312\python.exe" (
    set "PYTHON_CMD=C:\Python312\python.exe"
)
if not defined PYTHON_CMD (
    where py >nul 2>&1
    if !errorlevel! equ 0 (
        py -3.12 --version >nul 2>&1
        if !errorlevel! equ 0 (
            for /f "delims=" %%P in ('py -3.12 -c "import sys; print(sys.executable)"') do set "PYTHON_CMD=%%P"
        ) else (
            for /f "delims=" %%P in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do set "PYTHON_CMD=%%P"
        )
    )
)
if not defined PYTHON_CMD (
    where python >nul 2>&1
    if !errorlevel! equ 0 (
        for /f "delims=" %%P in ('python -c "import sys; print(sys.executable)" 2^>nul') do set "PYTHON_CMD=%%P"
    )
)

if not defined PYTHON_CMD (
    echo [ERROR] Python 3.10+ was not found on this machine.
    echo Please install Python 3.12 from https://www.python.org/downloads/
    echo or run: winget install --id Python.Python.3.12 --source winget
    pause
    exit /b 1
)

:: 2. Verify Python version >= 3.10
"%PYTHON_CMD%" -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)"
if %errorlevel% neq 0 (
    echo [ERROR] Python 3.10 or higher is required. Found:
    "%PYTHON_CMD%" --version
    pause
    exit /b 1
)

echo [OK] Using Python: "%PYTHON_CMD%"
"%PYTHON_CMD%" --version

:: 3. Create .venv if missing
if not exist ".venv\Scripts\python.exe" (
    echo [INFO] Creating virtual environment in .venv...
    "%PYTHON_CMD%" -m venv .venv
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
)

call ".venv\Scripts\activate.bat"

:: 4. Install dependencies if Flask/sklearn missing
python -c "import flask, sklearn, pandas, numpy, joblib" >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Upgrading pip and installing requirements...
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [ERROR] Dependency installation failed.
        pause
        exit /b 1
    )
)

:: 5. Bootstrap dataset, ML model, and SQLite if missing
echo [INFO] Verifying dataset, ML model, and SQLite initialization...
python -c "from app import bootstrap_application; info = bootstrap_application(); print('[OK] Bootstrapped:', info)"
if %errorlevel% neq 0 (
    echo [ERROR] Application bootstrap failed.
    pause
    exit /b 1
)

:: 6. Check if server is already listening on 127.0.0.1:5000
python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/api/status', timeout=2)" >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] SolarShield AI 2.0 is already running at http://127.0.0.1:5000
    goto :open_browser
)

:: 7. Start Flask in a separate visible window or wait until ready
echo [INFO] Starting SolarShield AI 2.0 server on http://127.0.0.1:5000 ...
start "SolarShield AI 2.0 Server" cmd /k cd /d "%~dp0" ^&^& call ".venv\Scripts\activate.bat" ^&^& python app.py

echo [INFO] Waiting for server readiness...
set /a TRIES=0
:wait_loop
set /a TRIES+=1
python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/api/status', timeout=2)" >nul 2>&1
if %errorlevel% equ 0 goto :open_browser
if %TRIES% geq 25 (
    echo [WARN] Server did not respond within 25 seconds. Check the server log window.
    pause
    exit /b 1
)
python -c "import time; time.sleep(1)" >nul 2>&1
goto :wait_loop

:open_browser
echo [OK] Server ready at http://127.0.0.1:5000
set "CHROME_EXE="
if exist "C:\Program Files\Google\Chrome\Application\chrome.exe" set "CHROME_EXE=C:\Program Files\Google\Chrome\Application\chrome.exe"
if not defined CHROME_EXE if exist "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" set "CHROME_EXE=C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
if not defined CHROME_EXE if exist "%LocalAppData%\Google\Chrome\Application\chrome.exe" set "CHROME_EXE=%LocalAppData%\Google\Chrome\Application\chrome.exe"

if defined CHROME_EXE (
    echo [INFO] Launching Google Chrome...
    start "" "%CHROME_EXE%" "http://127.0.0.1:5000"
) else (
    echo [INFO] Chrome not found at standard paths; opening default browser...
    start "" "http://127.0.0.1:5000" || (
        echo [INFO] Could not launch browser automatically.
        echo Open manually in your browser: http://127.0.0.1:5000
    )
)

echo [DONE] SolarShield AI 2.0 is active at http://127.0.0.1:5000
endlocal

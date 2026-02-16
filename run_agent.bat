@echo off
REM Batch script to run the autonomous error agent
REM This keeps the agent running and prevents the window from closing on error

setlocal enabledelayedexpansion

CD /d "%~dp0"

echo.
echo ============================================================
echo   Autonomous Error Monitoring Agent Launcher
echo ============================================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    echo Please run: setup.ps1 first
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if Ollama is accessible
echo Checking Ollama connectivity...
powershell -Command "try { Invoke-WebRequest -Uri 'http://localhost:11434/api/tags' -TimeoutSec 3 | Out-Null; exit 0 } catch { exit 1 }" >nul 2>&1

if errorlevel 1 (
    echo.
    echo WARNING: Cannot connect to Ollama at http://localhost:11434
    echo Please ensure Ollama is running: ollama serve
    echo.
    pause
)

REM Run the agent
echo.
echo Starting Autonomous Error Monitoring Agent...
echo Press Ctrl+C to stop
echo.

python src\main.py

REM If script reaches here, agent was stopped
echo.
echo Agent stopped. Press any key to close window...
pause

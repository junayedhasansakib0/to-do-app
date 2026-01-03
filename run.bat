@echo off
cd /d %~dp0

echo ========================================
echo   To-Do App Starting...
echo ========================================

:: Check if venv exists, if not create it
if not exist "venv" (
    echo Virtual environment not found. Creating venv...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment. Check if Python is installed and in PATH.
        pause
        exit /b 1
    )
)

:: Activate virtual environment
call venv\Scripts\activate
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment.
    pause
    exit /b 1
)

:: Upgrade pip and install requirements
echo Installing/updating dependencies...
pip install --upgrade pip >nul
pip install -r backend\requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install requirements.
    pause
    exit /b 1
)

:: Run backend server in a new window
echo Starting backend server...
start "To-Do App Backend" cmd /k "cd backend && python app.py"

:: Wait for server to start
timeout /t 4 /nobreak >nul

echo.
echo Backend running at: http://127.0.0.1:5000
echo Frontend opened in browser.
echo.
echo To stop the server, close the backend command window.
pause
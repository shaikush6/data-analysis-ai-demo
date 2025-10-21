@echo off
REM AI Data Analytics - Web App Startup Script for Windows

echo ================================================================
echo    AI-Powered Data Analysis - Web Interface
echo ================================================================
echo.

REM Check if .env file exists
if not exist .env (
    echo WARNING: No .env file found!
    echo.
    echo Please create a .env file with your OpenAI API key:
    echo   copy .env.example .env
    echo   # Then edit .env and add your OPENAI_API_KEY
    echo.
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist .venv (
    echo Creating virtual environment...
    python -m venv .venv
)

REM Activate virtual environment
echo Activating virtual environment...
call .venv\Scripts\activate.bat

REM Install/update dependencies
echo Installing dependencies...
pip install -q -r requirements.txt

echo.
echo Setup complete!
echo.
echo Starting web server...
echo    Open your browser to: http://localhost:5000
echo.
echo    Press Ctrl+C to stop the server
echo.
echo ================================================================
echo.

REM Start the Flask app
python app.py

pause

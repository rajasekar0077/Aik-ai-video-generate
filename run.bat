@echo off
REM Text-to-Video Generator - Windows Startup Script

echo ===============================================
echo Text-to-Video Generator
echo ===============================================
echo.

REM Check if venv exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate venv
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Run the app
echo.
echo Starting application...
echo Open your browser and go to: http://localhost:5000
echo.
cd app
python main.py

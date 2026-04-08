@echo off
setlocal enabledelayedexpansion

REM Set Python path
set PYTHONPATH=C:\Users\RK\AppData\Roaming\Python\Python314\site-packages

REM Set environment
set FLASK_APP=app.py
set FLASK_ENV=development
set FLASK_DEBUG=1

REM Change to app directory
cd /d "C:\Users\RK\OneDrive\Desktop\aik\text-to-video\app"

REM Run Flask
python app.py

pause

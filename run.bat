@echo off
echo ===================================================
echo  Starting Attendance System...
echo ===================================================

REM Check if .venv exists
if not exist ".venv" (
    echo Error: Virtual environment '.venv' not found!
    echo Please ensure you are in the correct directory.
    pause
    exit /b
)

REM Activate Virtual Environment
call .\.venv\Scripts\activate.bat

REM Run Server
echo.
echo Launching Django Server...
.\.venv\Scripts\python.exe manage.py runserver

pause

@echo off
REM SkillHub Startup Script for Windows

echo.
echo ========================================
echo    SkillHub - Startup Script
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Apply migrations
echo Applying database migrations...
python manage.py migrate

REM Create sample data if needed
echo Running sample data population...
python manage.py populate_data

REM Start development server
echo.
echo ========================================
echo    Starting Development Server
echo ========================================
echo.
echo Open your browser and visit: http://127.0.0.1:8000/
echo Admin Panel: http://127.0.0.1:8000/admin/
echo.
echo Admin Credentials:
echo   Username: admin
echo   Password: admin123
echo.
echo Test Accounts:
echo   Student - Username: student1, Password: student123
echo   Job Holder - Username: recruiter1, Password: recruiter123
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

python manage.py runserver

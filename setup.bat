@echo off
REM Face Authentication Attendance System - Windows Setup Script

echo ================================================
echo Face Authentication Attendance System Setup
echo ================================================
echo.

echo Checking Python version...
python --version
if %errorlevel% neq 0 (
    echo Error: Python not found. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo.
echo Installing Python dependencies...
echo This may take several minutes...
echo.

pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo.
    echo Error installing dependencies
    echo If dlib installation failed, you may need Visual C++ Build Tools
    echo Download from: https://visualstudio.microsoft.com/downloads/
    pause
    exit /b 1
)

echo.
echo Creating directory structure...

mkdir backend\data\faces 2>nul
mkdir backend\data\attendance 2>nul
mkdir backend\models 2>nul

echo Directories created

echo.
echo ================================================
echo Setup Complete!
echo ================================================
echo.
echo To start the system:
echo   1. cd backend
echo   2. python app.py
echo   3. Open browser to http://localhost:5000
echo.
echo For detailed documentation, see docs\DOCUMENTATION.md
echo.
pause

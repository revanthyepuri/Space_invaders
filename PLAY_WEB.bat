@echo off
REM ================================
REM Space Invaders Web - Quick Start
REM ================================

echo.
echo 🌐 SPACE INVADERS - Web Version
echo ================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ ERROR: Python is not installed
    pause
    exit /b 1
)

echo Installing pygbag (one-time setup)...
pip install pygbag

if %errorlevel% neq 0 (
    echo ❌ Failed to install pygbag
    pause
    exit /b 1
)

echo.
echo 🔨 Building web version...
echo (This may take a minute or two)
echo.

pygbag space_invaders_web.py

echo.
echo ✅ Done! Your game should open in the browser.
echo If not, visit: http://localhost:8000
echo.
pause

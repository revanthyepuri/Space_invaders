@echo off
REM ================================
REM Space Invaders - Quick Start
REM ================================

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo ❌ ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python from https://www.python.org
    echo Make sure to check "Add Python to PATH" during installation
    echo.
    pause
    exit /b 1
)

echo.
echo 🎮 SPACE INVADERS - Premium Edition
echo ================================
echo.

REM Check if pygame is installed
python -c "import pygame" >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing pygame...
    pip install pygame --user
    REM Verify installation by checking if pygame can be imported
    python -c "import pygame" >nul 2>&1
    if %errorlevel% neq 0 (
        echo ❌ Failed to install pygame
        pause
        exit /b 1
    )
)

echo ✅ Starting game...
echo.

REM Run the game
python space_invaders.py

REM If game crashes, pause so user can see the error
pause

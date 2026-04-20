@echo off
title RAG Project - Setup
echo ============================================
echo       Local RAG Pipeline - Setup
echo ============================================
echo.

:: Check Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo         Please install Python 3.10+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/3] Creating virtual environment...
if not exist "venv" (
    python -m venv venv
    echo       Virtual environment created.
) else (
    echo       Virtual environment already exists, skipping.
)

echo.
echo [2/4] Activating virtual environment and upgrading pip...
call venv\Scripts\activate.bat
python -m pip install --upgrade pip

echo.
echo [3/4] Installing backend dependencies...
pip install -r backend\requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install backend dependencies.
    pause
    exit /b 1
)

echo.
echo [4/4] Installing frontend dependencies...
pip install streamlit requests
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install frontend dependencies.
    pause
    exit /b 1
)

echo.
echo ============================================
echo       Setup completed successfully!
echo ============================================
echo.
echo NEXT STEPS:
echo   1. Make sure Ollama is installed (https://ollama.com)
echo   2. Run: ollama serve
echo   3. Run: ollama pull llama3
echo   4. Run: run.bat
echo.
pause

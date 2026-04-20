@echo off
title RAG Project - Run
echo ============================================
echo       Local RAG Pipeline - Running
echo ============================================
echo.

:: Check virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found.
    echo         Please run setup.bat first.
    pause
    exit /b 1
)

:: Activate virtual environment
call venv\Scripts\activate.bat

echo [0/2] Checking if Ollama is running...
powershell -Command "$t = New-Object Net.Sockets.TcpClient; try { $t.Connect('127.0.0.1', 11434); $t.Close(); echo 'Ollama detected.' } catch { echo 'Ollama NOT detected.'; exit 1 }" >nul 2>&1
if %errorlevel% == 0 goto ollama_ok

echo.
echo [WARNING] Ollama does not seem to be running on http://localhost:11434
echo           The RAG chain will fail without it.
echo.
echo           Please:
echo           1. Open a NEW terminal and run: ollama serve
echo           2. Make sure you have the model: ollama pull phi3
echo.
echo           Note: You can override the model by setting OLLAMA_MODEL
echo           e.g., set OLLAMA_MODEL=mistral before running this script.
echo.
set /p start_anyway="Do you want to start the services anyway? (y/n): "
if /i "%start_anyway%" neq "y" exit /b 1

:ollama_ok
echo.
echo [1/2] Starting backend (FastAPI on http://localhost:8000)...
start "RAG Backend" cmd /k "cd /d %~dp0 && call venv\Scripts\activate.bat && uvicorn app.main:app --reload --app-dir backend"

:: Wait a moment for the backend to start
timeout /t 3 /nobreak >nul

echo [2/2] Starting frontend (Streamlit on http://localhost:8501)...
start "RAG Frontend" cmd /k "cd /d %~dp0 && call venv\Scripts\activate.bat && streamlit run frontend\streamlit_app.py"

echo.
echo ============================================
echo       Both services are starting!
echo ============================================
echo.
echo   Backend  : http://localhost:8000
echo   Frontend : http://localhost:8501
echo   API Docs : http://localhost:8000/docs
echo.
echo   Close the "RAG Backend" and "RAG Frontend"
echo   windows to stop the services.
echo.
pause

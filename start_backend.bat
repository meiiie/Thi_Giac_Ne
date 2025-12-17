@echo off
REM Backend Starter Script - Runs Python in isolated environment
REM This script is called by Electron to start the backend

set KMP_DUPLICATE_LIB_OK=TRUE
set OMP_NUM_THREADS=1
set MKL_THREADING_LAYER=GNU
set PYTHONUNBUFFERED=1

REM Get the directory where this script is located
set SCRIPT_DIR=%~dp0

REM Change to that directory
cd /d "%SCRIPT_DIR%"

REM Run Python backend
call "%SCRIPT_DIR%.venv\Scripts\python.exe" -m backend.app.main

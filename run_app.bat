
@echo off
echo Starting Traffic Counting App...

REM Fix for OpenMP Runtime Error
set KMP_DUPLICATE_LIB_OK=TRUE

REM Activate Virtual Environment
call .\.venv\Scripts\activate

REM Check if activation worked
if %errorlevel% neq 0 (
    echo Failed to activate virtual environment!
    echo Please ensure .venv exists.
    pause
    exit /b 1
)

cd frontend
echo Starting Electron + React...
npm run electron:dev
pause

@echo off
title TOUR AI Launcher
cd /d "%~dp0"

echo ================================================================
echo              KHOI CHAY HE THONG TOUR AI
echo ================================================================
echo.

:: 1. Khoi dong AI Backend (Port 8000)
echo [1/2] Khoi dong AI Backend (Port 8000)...
start "AI Backend (Port 8000)" cmd /k "cd /d ""%~dp0algorithm"" && py -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload"

:: 2. Khoi dong Frontend React (Port 3000)
echo [2/2] Khoi dong Frontend React (Port 3000)...
start "Frontend React (Port 3000)" cmd /k "cd /d ""%~dp0frontend"" && npm run dev -- --port 3000"

echo.
echo ================================================================
echo           TAT CA DICH VU DANG DUOC KHOI CHAY!
echo ================================================================
echo   - Frontend:    http://localhost:3000
echo   - AI Backend:  http://localhost:8000
echo   - API Docs:    http://localhost:8000/docs
echo ================================================================
echo   De tat ung dung, vui long dong cac cua so dong lenh mau den.
echo ================================================================
echo.
pause

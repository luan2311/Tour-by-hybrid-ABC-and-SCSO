@echo off
echo ================================================
echo Đang khởi chạy dự án TOUR AI (Unified Backend)...
echo ================================================

:: 1. Khởi động Unified AI Backend (FastAPI - Port 8000)
echo --^> Khởi động AI Backend (Port 8000)
cd algorithm
start "AI Backend (Port 8000)" cmd /c "py -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload"
cd ..

:: 2. Khởi động Frontend React (Port 3000)
echo --^> Khởi động Frontend Vite (Port 3000)
cd frontend
start "Frontend React (Port 3000)" cmd /c "npm run dev -- --port 3000"
cd ..

echo ================================================
echo       Tất cả dịch vụ đang được khởi chạy!       
echo       Kiến trúc: Frontend + Python Unified Backend
echo ================================================
echo Frontend:  http://localhost:3000
echo AI Backend: http://localhost:8000
echo ================================================
echo Để tắt ứng dụng, hãy tắt các cửa sổ dòng lệnh đen vừa mở.
echo.
pause

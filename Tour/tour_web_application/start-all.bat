@echo off
echo ================================================
echo Đang khởi chạy dự án Tour Web Application...
echo ================================================

:: 1. Khởi động AI Microservice (Port 8000)
echo --^> Khởi động AI Microservice (Port 8000)
cd algorithm
start "AI Microservice (Port 8000)" cmd /c "py -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload"
cd ..

:: 2. Khởi động Backend Node.js (Port 5000)
echo --^> Khởi động Backend Node.js (Port 5000)
cd backend
start "Backend Node.js (Port 5000)" cmd /c "npm run dev"
cd ..

:: 3. Khởi động Frontend React (Port 3000)
echo --^> Khởi động Frontend Vite (Port 3000)
cd frontend
start "Frontend React (Port 3000)" cmd /c "npm run dev -- --port 3000"
cd ..

echo ================================================
echo       Tất cả dịch vụ đang được khởi chạy!       
echo       Các cửa sổ dòng lệnh độc lập đã được mở.
echo ================================================
echo Frontend:  http://localhost:3000
echo Backend:   http://localhost:5000
echo AI Python: http://localhost:8000
echo Để tắt ứng dụng, hãy tắt các cửa sổ dòng lệnh đen vừa mở.
echo.
pause

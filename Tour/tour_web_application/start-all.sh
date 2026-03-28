#!/bin/bash

# --- Script khởi chạy đồng thời Frontend, Backend và AI Microservice ---

# Màu sắc hiển thị terminal
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Đang khởi chạy dự án Tour Web Application...${NC}"

# 1. Khởi động Python Microservice (Port 8000)
echo -e "${GREEN}--> Khởi động AI Microservice (Port 8000)${NC}"
cd algorithm
# Lưu ý: Lệnh uvicorn phải được cài đặt trong môi trường Python
py -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload &
cd ..

# 2. Khởi động Backend Node.js (Port 5000)
echo -e "${BLUE}--> Khởi động Backend Node.js (Port 5000)${NC}"
cd backend
npm run dev &
cd ..

# 3. Khởi động Frontend React (Port 3000)
echo -e "${YELLOW}--> Khởi động Frontend Vite (Port 3000)${NC}"
cd frontend
# Truyền parameter port 3000 để đè lên port 5173 mặc định của Vite
npm run dev -- --port 3000 &
cd ..

echo -e "${GREEN}================================================${NC}"
echo -e "${GREEN}      Tất cả dịch vụ đang được khởi chạy!       ${NC}"
echo -e "${GREEN}================================================${NC}"
echo -e "Frontend:  http://localhost:3000"
echo -e "Backend:   http://localhost:5000"
echo -e "AI Python: http://localhost:8000"
echo -e "Để tắt tất cả, bấm ${YELLOW}Ctrl + C${NC}"

# Giữ script chạy để tất cả các process con (background jobs) cùng chạy
wait

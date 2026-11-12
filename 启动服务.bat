@echo off
chcp 65001 >nul
echo Starting backend on http://127.0.0.1:8000 ...
cd /d "%~dp0backend"
start "backend-8000" /min D:\python\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
timeout /t 6 /nobreak >nul
echo Starting frontend on http://localhost:5173 ...
cd /d "%~dp0front"
start "frontend-5173" /min cmd /c "npm run dev"
echo.
echo Backend : http://127.0.0.1:8000/docs
echo Frontend: http://localhost:5173
echo Close these two windows to stop the services.

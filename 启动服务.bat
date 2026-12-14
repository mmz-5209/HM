@echo off
cd /d "%~dp0"
set PATH=D:\python;D:\nodejs;%PATH%

echo ============================================
echo   Charging Pile Reservation - Start Services
echo ============================================
echo.

REM ---------- backend 8000 ----------
netstat -ano | findstr ":8000" | findstr LISTENING >nul
if errorlevel 1 goto START_BACKEND
echo [Backend] port 8000 already running, skip
goto AFTER_BACKEND

:START_BACKEND
echo [Backend] starting http://127.0.0.1:8000 ...
start "backend-8000" cmd /k "cd /d "%~dp0backend" && D:\python\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000"

:AFTER_BACKEND

REM ---------- frontend 5174 ----------
netstat -ano | findstr ":5174" | findstr LISTENING >nul
if errorlevel 1 goto START_FRONTEND
echo [Frontend] port 5174 already running, skip
goto AFTER_FRONTEND

:START_FRONTEND
echo [Frontend] starting http://localhost:5174 ...
start "frontend-5174" cmd /k "cd /d "%~dp0front" && D:\nodejs\npm.cmd run dev"

:AFTER_FRONTEND

echo.
echo ============================================
echo  Backend docs : http://127.0.0.1:8000/docs
echo  Frontend     : http://localhost:5174
echo  Keep the two opened windows open.
echo ============================================
echo.
pause

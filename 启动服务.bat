@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PATH=D:\python;D:\nodejs;%PATH%

echo ============================================
echo   共享充电桩预约调度系统 - 启动服务
echo ============================================
echo.

REM ---------- backend 8000 ----------
netstat -ano | findstr ":8000" | findstr LISTENING >nul
if %errorlevel%==0 (
  echo [Backend] port 8000 already running, skip
) else (
  echo [Backend] starting http://127.0.0.1:8000 ...
  start "backend-8000" cmd /k "cd /d %~dp0backend && D:\python\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000"
)

timeout /t 5 /nobreak >nul

REM ---------- frontend 5174 ----------
netstat -ano | findstr ":5174" | findstr LISTENING >nul
if %errorlevel%==0 (
  echo [Frontend] port 5174 already running, skip
) else (
  echo [Frontend] starting http://localhost:5174 ...
  start "frontend-5174" cmd /k "cd /d %~dp0front && D:\nodejs\npm.cmd run dev"
)

echo.
echo ============================================
echo  Backend docs : http://127.0.0.1:8000/docs
echo  Frontend     : http://localhost:5174
echo  Keep the two opened windows open.
echo ============================================
echo.
pause
@echo off
cd /d "%~dp0backend"
set PATH=D:\python;D:\nodejs;%PATH%

title Backend LAN (0.0.0.0:8000)

echo ============================================
echo   Backend - LAN mode (0.0.0.0:8000)
echo ============================================
echo.

echo [Clean] stop old 8000 process...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000" ^| findstr LISTENING') do (
  taskkill /PID %%a /F >nul 2>&1
)
timeout /t 2 /nobreak >nul

echo [Start] uvicorn --host 0.0.0.0 --port 8000
echo [Tip] Keep this window open.
echo.
D:\python\python.exe -m uvicorn main:app --host 0.0.0.0 --port 8000
echo [Backend stopped]
pause

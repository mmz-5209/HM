@echo off
chcp 65001 >nul
echo Stopping backend (8000) and frontend (5173) ...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000" ^| findstr LISTENING') do taskkill /f /pid %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5173" ^| findstr LISTENING') do taskkill /f /pid %%a >nul 2>&1
echo Done. Ports 8000 / 5173 released.

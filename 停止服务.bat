@echo off
chcp 65001 >nul
echo Stopping backend (8000) and frontend (5174) ...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8000" ^| findstr LISTENING') do taskkill /f /pid %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5174" ^| findstr LISTENING') do taskkill /f /pid %%a >nul 2>&1
echo Done. Ports 8000 / 5174 released.

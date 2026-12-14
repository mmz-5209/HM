@echo off
title Install cpolar
echo ============================================
echo   STEP 1: Install cpolar
echo ============================================
echo.
echo Installing cpolar. If a Windows User Account Control popup appears, click YES.
echo It takes about 1 minute. Please wait...
echo.
msiexec /i "%~dp0cpolar_amd64.msi" /qb /norestart
echo.
echo Install finished. Opening cpolar website to register...
start https://www.cpolar.com/
pause

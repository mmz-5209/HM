@echo off
title Setup cpolar token
echo ============================================
echo   STEP 2: Setup cpolar token
echo ============================================
echo.
echo 1. Go to https://www.cpolar.com/ and register / login
echo 2. Open the "Verification" or "Authtoken" page
echo 3. Copy your authtoken (a long string)
echo.
echo Right-click to PASTE the token here, then press Enter:
echo.
set /p TOKEN=Paste token: 
echo.
echo Configuring...
"C:\Program Files\cpolar\cpolar.exe" authtoken %TOKEN%
echo.
echo Done. Now run step3_tunnel.bat
pause

@echo off
chcp 65001 >nul
echo ============================================
echo   Fix LAN connection for phone testing
echo   (Administrator required)
echo ============================================
echo.
net session >nul 2>&1
if %errorlevel% neq 0 (
  echo Requesting administrator privilege...
  powershell -Command "Start-Process '%~f0' -Verb RunAs"
  exit /b
)
echo [OK] Administrator privilege confirmed
echo.

echo [1/3] Set WiFi network profile to Private...
powershell -NoProfile -Command "Get-NetConnectionProfile | Where-Object {$_.InterfaceAlias -eq 'WLAN'} | Set-NetConnectionProfile -NetworkCategory Private"
echo    done

echo [2/3] Allow port 8000 in firewall...
netsh advfirewall firewall delete rule name="allow-8000-lan" >nul 2>&1
netsh advfirewall firewall add rule name="allow-8000-lan" dir=in action=allow protocol=TCP localport=8000 profile=any
echo    done

echo [3/3] Verify firewall rule:
netsh advfirewall firewall show rule name="allow-8000-lan" | findstr /i "enabled action localport"
echo.
echo PC LAN IP : 10.153.180.45
echo WiFi name : CFEC 3
echo Make sure phone connects to the SAME WiFi.
echo.
pause

@echo off
chcp 65001 >nul
echo ============================================
echo   放行 8000 端口供手机真机调试
echo ============================================
echo.
net session >nul 2>&1
if %errorlevel% neq 0 (
  echo [提示] 当前不是管理员权限，正在申请提升...
  powershell -Command "Start-Process '%~f0' -Verb RunAs"
  exit /b
)
echo [管理员] 正在添加防火墙入站规则...
netsh advfirewall firewall delete rule name="allow-8000-lan" >nul 2>&1
netsh advfirewall firewall add rule name="allow-8000-lan" dir=in action=allow protocol=TCP localport=8000 profile=private,domain
if %errorlevel%==0 (
  echo [成功] 已放行 8000 端口
) else (
  echo [失败] 请手动在 Windows 防火墙里放行 8000
)
echo.
echo 电脑局域网 IP：10.153.180.45
echo 手机需与电脑连接同一个 WiFi
echo.
pause

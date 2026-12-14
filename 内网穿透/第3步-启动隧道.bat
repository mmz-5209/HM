@echo off
chcp 65001 >nul
title cpolar 隧道 - 保持窗口打开
echo ============================================
echo   第2步: 启动内网穿透隧道
echo ============================================
echo.
echo 保持此窗口打开！关闭窗口隧道就断了。
echo 启动后窗口会显示一个 https://xxx.cpolar.cn 的地址，
echo 把这个地址发给 WorkBuddy 让它配置到小程序里。
echo.
echo 正在启动...
echo.
"C:\Program Files\cpolar\cpolar.exe" http 8000
pause

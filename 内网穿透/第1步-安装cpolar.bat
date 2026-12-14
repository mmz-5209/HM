@echo off
chcp 65001 >nul
title 安装 cpolar
echo ============================================
echo   第1步: 安装 cpolar 内网穿透客户端
echo ============================================
echo.
echo 即将安装 cpolar，看到用户账户控制弹窗请点"是"
echo 安装过程约 1 分钟，完成后自动关闭
echo.
pause
msiexec /i "%~dp0cpolar_amd64.msi" /qb /norestart
echo.
echo 安装完成！
echo 按任意键打开 cpolar 官网（去注册账号拿 token）...
pause >nul
start https://www.cpolar.com/

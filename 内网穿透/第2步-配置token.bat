@echo off
chcp 65001 >nul
title 配置 cpolar token
echo ============================================
echo   第2步: 配置 cpolar 账号 token
echo ============================================
echo.
echo 先去官网注册并登录，拿到你的 authtoken：
echo   1. 浏览器打开 https://www.cpolar.com/
echo   2. 右上角注册 / 登录
echo   3. 登录后进入「验证」或「Authtoken」页面
echo   4. 复制那串很长的 token
echo.
echo 下面把 token 粘贴进来，右键粘贴，然后回车：
echo.
set /p TOKEN=请粘贴 token: 
echo.
echo 正在配置...
"C:\Program Files\cpolar\cpolar.exe" authtoken %TOKEN%
echo.
echo 配置完成！接下来运行「第3步-启动隧道.bat」
pause

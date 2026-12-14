@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo.
echo   海大就业导航 · 本地预览
echo   ----------------------------------------
echo   地址: http://127.0.0.1:8777
echo   关闭此窗口即停止服务
echo.
start "" http://127.0.0.1:8777/index.html
python -m http.server 8777 --bind 127.0.0.1
pause

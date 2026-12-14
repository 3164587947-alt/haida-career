@echo off
cd /d "%~dp0"

echo.
echo   Haida Career - local preview
echo   ----------------------------------------
echo   URL:    http://127.0.0.1:8780/
echo   Close this window to stop the server.
echo.

start "" http://127.0.0.1:8780/index.html
python -m http.server 8780 --bind 127.0.0.1
pause

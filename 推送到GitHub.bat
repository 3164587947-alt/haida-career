@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ============================================
echo   推送海大就业导航到 GitHub
echo ============================================
echo.

git remote -v
echo.
echo 正在推送，稍等片刻...
echo 如果弹出 GitHub 登录窗口，点 "Sign in with your browser"
echo 然后按提示在浏览器里完成授权即可。
echo.

git push -u origin main

echo.
if %errorlevel%==0 (
    echo [成功] 代码已推送
    echo 打开 https://github.com/3164587947-alt/haida-career 查看
) else (
    echo [失败] 请把上面的报错截图发给助手
)
echo.
pause

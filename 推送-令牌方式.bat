@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ============================================
echo   用访问令牌推送（不依赖浏览器授权）
echo ============================================
echo.
echo 【第 1 步】生成令牌
echo   用 Edge 或 Chrome 打开下面这个地址（不要用夸克）：
echo.
echo     https://github.com/settings/tokens/new
echo.
echo   - Note 填：haida-career
echo   - Expiration 选 90 days
echo   - 下面 repo 那一项要打勾
echo   - 拉到底点绿色按钮 Generate token
echo   - 复制那串 ghp_ 开头的字符（只显示一次，务必先复制）
echo.
echo ============================================
echo.
pause

echo.
echo 【第 2 步】下面会依次问你用户名和密码
echo   Username  输入：3164587947-alt
echo   Password  粘贴刚才那串 ghp_ 令牌
echo   （粘贴时屏幕不显示字符，是正常的，粘完直接回车）
echo.

set GIT_TERMINAL_PROMPT=1
git -c credential.helper= push -u origin main

echo.
if %errorlevel%==0 (
    echo ============================================
    echo   [成功] 代码已推送
    echo   打开 https://github.com/3164587947-alt/haida-career
    echo ============================================
) else (
    echo ============================================
    echo   [失败] 把上面三行报错截图发给助手
    echo ============================================
)
echo.
pause

@echo off
cd /d "%~dp0"

echo ==================================================
echo   Push project to GitHub
echo ==================================================
echo.

echo STEP 1  Open this URL in Edge or Chrome, create a token:
echo         https://github.com/settings/tokens/new
echo.
echo         Note:       haida-career
echo         Expiration: 90 days
echo         Scope:      check the box "repo"
echo         Click Generate token, copy the ghp_... string
echo.

pause

echo.
echo STEP 2  Enter your GitHub username and paste the token below.
echo         Username: 3164587947-alt
echo         Password: the ghp_... token (will not show while typing)
echo.

set GIT_TERMINAL_PROMPT=1
git -c credential.helper= push -u origin main

echo.
if errorlevel 1 (
    echo [FAILED] Screenshot this window and send it back.
) else (
    echo [OK] Pushed.
    echo https://github.com/3164587947-alt/haida-career
)
echo.
pause

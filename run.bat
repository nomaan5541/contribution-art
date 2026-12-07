@echo off
setlocal
python --version >nul 2>&1
if errorlevel 1 (
    echo Python 3 is required. Install Python and try again.
    pause
    exit /b 1
)

echo === GitHub Contribution Graph Pixel Art ===
set /p YEAR="Enter year (e.g. 2024): "
set /p TEXT="Enter text (max ~13-15 chars): "

python draw.py --year %YEAR% --text "%TEXT%" --preview
if errorlevel 1 (
    pause
    exit /b 1
)

echo.
set /p CONFIRM="Create these commits in this repo? (y/n): "
if /i "%CONFIRM%"=="y" (
    python draw.py --year %YEAR% --text "%TEXT%"
    echo.
    echo Done. Run "git push" to push to GitHub.
) else (
    echo Cancelled.
)
pause

@echo off
chcp 65001 >nul
title DCU Quran Translator - Web UI
setlocal

echo ============================================
echo   DCU Quran Translator - Starting Web UI
echo ============================================
echo.

:: Check virtual environment
if not exist .venv\Scripts\activate.bat (
    echo [ERROR] Virtual environment not found.
    echo Please run setup.bat first.
    pause
    exit /b 1
)

:: Activate and start
call .venv\Scripts\activate.bat

echo Starting Flask server...
echo Open your browser to: http://localhost:5000
echo Press Ctrl+C to stop the server.
echo.

:: Start Flask in the background and open browser
start /b python -c "import time; time.sleep(2); import webbrowser; webbrowser.open('http://localhost:5000')" >nul 2>&1

python -c "from ui.app import app; app.run(host='0.0.0.0', port=5000, debug=False)"

pause

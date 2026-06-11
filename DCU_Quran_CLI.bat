@echo off
chcp 65001 >nul
title DCU Quran Translator - CLI
setlocal

echo ============================================
echo   DCU Quran Translator - Command Line
echo ============================================
echo.

:: Check virtual environment
if not exist .venv\Scripts\activate.bat (
    echo [ERROR] Virtual environment not found.
    echo Please run setup.bat first.
    pause
    exit /b 1
)

call .venv\Scripts\activate.bat

echo Usage: translate ^<surah^> ^<ayah^>
echo Example: translate 1 1
echo Example: translate 2 255
echo.
echo Type 'exit' to quit.
echo.

:loop
set /p CMD=
if /i "%CMD%"=="exit" goto :eof
if /i "%CMD%"=="quit" goto :eof

python -m engine.cli %CMD%
echo.
goto loop

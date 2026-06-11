@echo off
chcp 65001 >nul
title DCU Quran Translator - Setup
setlocal EnableDelayedExpansion

echo ============================================
echo   DCU Quran Translator - Windows Setup
echo ============================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH.
    echo.
    echo Please install Python 3.10 or newer from:
    echo   https://www.python.org/downloads/
    echo.
    echo IMPORTANT: During installation, check:
    echo   "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

for /f "tokens=2" %%a in ('python --version 2^>^&1') do set PYVER=%%a
echo [OK] Found Python %PYVER%

:: Create virtual environment
echo.
echo [1/4] Creating Python virtual environment...
if exist .venv (
    echo        Virtual environment already exists. Skipping.
) else (
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created.
)

:: Install dependencies
echo.
echo [2/4] Installing dependencies (Flask)...
call .venv\Scripts\pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)
echo [OK] Dependencies installed.

:: Check database
echo.
echo [3/4] Checking database...
if exist data\quran_dcu.db (
    echo [OK] Database found: data\quran_dcu.db
) else (
    echo [WARN] Database not found! Please copy data\quran_dcu.db to this folder.
)

:: Create desktop shortcuts
echo.
echo [4/4] Creating shortcuts...
set "DESKTOP=%USERPROFILE%\Desktop"

:: Web UI shortcut
echo Set oWS = WScript.CreateObject("WScript.Shell") > "%TEMP%\CreateShortcuts.vbs"
echo sLinkFile = "%DESKTOP%\DCU Quran WebUI.lnk" >> "%TEMP%\CreateShortcuts.vbs"
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> "%TEMP%\CreateShortcuts.vbs"
echo oLink.TargetPath = "%~dp0Start_DCU_Quran_WebUI.bat" >> "%TEMP%\CreateShortcuts.vbs"
echo oLink.WorkingDirectory = "%~dp0" >> "%TEMP%\CreateShortcuts.vbs"
echo ' oLink.IconLocation = "%~dp0ui\static\favicon.ico, 0" >> "%TEMP%\CreateShortcuts.vbs"
echo oLink.Description = "Start DCU Quran Translator Web UI" >> "%TEMP%\CreateShortcuts.vbs"
echo oLink.Save >> "%TEMP%\CreateShortcuts.vbs"

:: CLI shortcut
echo sLinkFile = "%DESKTOP%\DCU Quran CLI.lnk" >> "%TEMP%\CreateShortcuts.vbs"
echo Set oLink = oWS.CreateShortcut(sLinkFile) >> "%TEMP%\CreateShortcuts.vbs"
echo oLink.TargetPath = "%~dp0DCU_Quran_CLI.bat" >> "%TEMP%\CreateShortcuts.vbs"
echo oLink.WorkingDirectory = "%~dp0" >> "%TEMP%\CreateShortcuts.vbs"
echo oLink.Description = "DCU Quran Translator Command Line" >> "%TEMP%\CreateShortcuts.vbs"
echo oLink.Save >> "%TEMP%\CreateShortcuts.vbs"

cscript /nologo "%TEMP%\CreateShortcuts.vbs"
del "%TEMP%\CreateShortcuts.vbs"

echo [OK] Shortcuts created on Desktop.

echo.
echo ============================================
echo   Setup Complete!
echo ============================================
echo.
echo You can now launch DCU Quran Translator:
echo   - Double-click "DCU Quran WebUI" on your Desktop
echo   - Or run: Start_DCU_Quran_WebUI.bat
echo.
echo Command Line:
echo   - Double-click "DCU Quran CLI" on your Desktop
echo   - Or run: DCU_Quran_CLI.bat
echo.
pause

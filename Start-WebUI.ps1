#Requires -Version 5.1
<#
.SYNOPSIS
    Start DCU Quran Translator Web UI
.DESCRIPTION
    Activates virtual environment, starts Flask server, opens browser.
#>

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
$VenvPath = Join-Path $ProjectRoot ".venv"
$PythonPath = Join-Path $VenvPath "Scripts\python.exe"

function Write-Ok { param([string]$Text) Write-Host "  [OK] $Text" -ForegroundColor Green }
function Write-Error { param([string]$Text) Write-Host "  [ERROR] $Text" -ForegroundColor Red }

Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  DCU Quran Translator - Starting Web UI" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Check virtual environment
if (-not (Test-Path $PythonPath)) {
    Write-Error "Virtual environment not found. Please run setup.ps1 first."
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Ok "Virtual environment found."

# Check database
$DbPath = Join-Path $ProjectRoot "data\quran_dcu.db"
if (-not (Test-Path $DbPath)) {
    Write-Error "Database not found. Please run: python build.py"
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Ok "Database found."

# Start browser after delay
Write-Ok "Starting browser..."
Start-Process powershell -ArgumentList "-Command Start-Sleep -Seconds 3; Start-Process 'http://localhost:5000'" -WindowStyle Hidden

Write-Host ""
Write-Host "Starting Flask server on http://localhost:5000" -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop the server." -ForegroundColor Yellow
Write-Host ""

# Start Flask
& $PythonPath -c "from ui.app import app; app.run(host='0.0.0.0', port=5000, debug=False)"

Write-Host ""
Read-Host "Server stopped. Press Enter to close"

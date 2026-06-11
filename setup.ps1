#Requires -Version 5.1
<#
.SYNOPSIS
    DCU Quran Translator - Windows Setup (PowerShell)
.DESCRIPTION
    One-time setup: checks Python, creates virtual environment,
    installs dependencies, creates desktop shortcuts.
#>

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
$VenvPath = Join-Path $ProjectRoot ".venv"
$DesktopPath = [Environment]::GetFolderPath("Desktop")

function Write-Header {
    param([string]$Text)
    Write-Host ""
    Write-Host "============================================" -ForegroundColor Cyan
    Write-Host "  $Text" -ForegroundColor Cyan
    Write-Host "============================================" -ForegroundColor Cyan
    Write-Host ""
}

function Write-Ok {
    param([string]$Text)
    Write-Host "  [OK] $Text" -ForegroundColor Green
}

function Write-Error {
    param([string]$Text)
    Write-Host "  [ERROR] $Text" -ForegroundColor Red
}

function Write-Warn {
    param([string]$Text)
    Write-Host "  [WARN] $Text" -ForegroundColor Yellow
}

Write-Header "DCU Quran Translator - Windows Setup"

# --- Check Python ---
Write-Host "[1/5] Checking Python installation..."
try {
    $PyVersion = (python --version 2>&1).ToString()
    if ($PyVersion -match "Python (\d+\.\d+)") {
        $PyVer = $Matches[1]
        Write-Ok "Found Python $PyVer"
    } else {
        throw "Could not detect Python version"
    }
} catch {
    Write-Error "Python is not installed or not in PATH."
    Write-Host ""
    Write-Host "Please install Python 3.10+ from: https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host "IMPORTANT: Check 'Add Python to PATH' during installation." -ForegroundColor Yellow
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

# --- Create virtual environment ---
Write-Host "[2/5] Creating Python virtual environment..."
if (Test-Path $VenvPath) {
    Write-Warn "Virtual environment already exists. Skipping."
} else {
    python -m venv $VenvPath
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Failed to create virtual environment."
        Read-Host "Press Enter to exit"
        exit 1
    }
    Write-Ok "Virtual environment created."
}

# --- Install dependencies ---
Write-Host "[3/5] Installing dependencies (Flask)..."
$PipPath = Join-Path $VenvPath "Scripts\pip.exe"
& $PipPath install -r (Join-Path $ProjectRoot "requirements.txt")
if ($LASTEXITCODE -ne 0) {
    Write-Error "Failed to install dependencies."
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Ok "Dependencies installed."

# --- Check database ---
Write-Host "[4/5] Checking database..."
$DbPath = Join-Path $ProjectRoot "data\quran_dcu.db"
if (Test-Path $DbPath) {
    $DbSize = (Get-Item $DbPath).Length / 1MB
    Write-Ok "Database found: data\quran_dcu.db ({0:N1} MB)" -f $DbSize
} else {
    Write-Warn "Database not found. Run 'python build.py' to create it."
}

# --- Create shortcuts ---
Write-Host "[5/5] Creating desktop shortcuts..."
try {
    $WshShell = New-Object -ComObject WScript.Shell

    # Web UI shortcut
    $Shortcut = $WshShell.CreateShortcut((Join-Path $DesktopPath "DCU Quran WebUI.lnk"))
    $Shortcut.TargetPath = "powershell.exe"
    $Shortcut.Arguments = "-ExecutionPolicy Bypass -File `"$ProjectRoot\Start-WebUI.ps1`""
    $Shortcut.WorkingDirectory = $ProjectRoot
    $Shortcut.Description = "Start DCU Quran Translator Web UI"
    $Shortcut.IconLocation = "powershell.exe, 0"
    $Shortcut.Save()

    # CLI shortcut
    $Shortcut = $WshShell.CreateShortcut((Join-Path $DesktopPath "DCU Quran CLI.lnk"))
    $Shortcut.TargetPath = "powershell.exe"
    $Shortcut.Arguments = "-ExecutionPolicy Bypass -File `"$ProjectRoot\Start-CLI.ps1`""
    $Shortcut.WorkingDirectory = $ProjectRoot
    $Shortcut.Description = "DCU Quran Translator Command Line"
    $Shortcut.IconLocation = "powershell.exe, 0"
    $Shortcut.Save()

    Write-Ok "Shortcuts created on Desktop."
} catch {
    Write-Warn "Could not create shortcuts: $_"
}

Write-Header "Setup Complete!"
Write-Host "You can now launch DCU Quran Translator:" -ForegroundColor Green
Write-Host "  - Double-click 'DCU Quran WebUI' on your Desktop" -ForegroundColor White
Write-Host "  - Or run: .\Start-WebUI.ps1" -ForegroundColor White
Write-Host ""
Write-Host "Command Line:" -ForegroundColor Green
Write-Host "  - Double-click 'DCU Quran CLI' on your Desktop" -ForegroundColor White
Write-Host "  - Or run: .\Start-CLI.ps1" -ForegroundColor White
Write-Host ""
Read-Host "Press Enter to exit"

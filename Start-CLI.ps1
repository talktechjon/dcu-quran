#Requires -Version 5.1
<#
.SYNOPSIS
    DCU Quran Translator - Command Line Interface
.DESCRIPTION
    Interactive CLI for verse translation and analysis.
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
Write-Host "  DCU Quran Translator - CLI" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Check virtual environment
if (-not (Test-Path $PythonPath)) {
    Write-Error "Virtual environment not found. Please run setup.ps1 first."
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Ok "Virtual environment found."
Write-Host ""
Write-Host "Usage: translate <surah> <ayah>" -ForegroundColor Yellow
Write-Host "Example: translate 1 1" -ForegroundColor Yellow
Write-Host "Example: translate 2 255" -ForegroundColor Yellow
Write-Host "Type 'exit' or 'quit' to close." -ForegroundColor Yellow
Write-Host ""

while ($true) {
    $InputLine = Read-Host ">"
    $Tokens = $InputLine -split '\s+'
    $Command = $Tokens[0].ToLower()

    if ($Command -eq "exit" -or $Command -eq "quit") {
        break
    }
    if ($Command -eq "") {
        continue
    }

    & $PythonPath -m engine.cli @Tokens
    Write-Host ""
}

Write-Host "Goodbye!" -ForegroundColor Green

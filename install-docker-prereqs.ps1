# Docker Prerequisites Installation Script for Windows
# Run this in PowerShell as Administrator

Write-Host "=== Docker Prerequisites Installation ===" -ForegroundColor Green
Write-Host ""

# Check if running as administrator
if (-NOT ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")) {
    Write-Host "ERROR: Please run this script as Administrator!" -ForegroundColor Red
    Write-Host "Right-click PowerShell and select 'Run as Administrator'"
    exit 1
}

# Enable WSL
Write-Host "Step 1: Enabling Windows Subsystem for Linux (WSL)..." -ForegroundColor Yellow
dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart

# Enable Virtual Machine Platform
Write-Host "Step 2: Enabling Virtual Machine Platform..." -ForegroundColor Yellow
dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart

# Set WSL default version to 2
Write-Host "Step 3: Setting WSL default version to 2..." -ForegroundColor Yellow
wsl --set-default-version 2

Write-Host ""
Write-Host "=== Prerequisites Enabled! ===" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. RESTART your computer"
Write-Host "2. Download and install Docker Desktop from: https://www.docker.com/products/docker-desktop"
Write-Host "3. After Docker is installed, run: docker-compose up -d"
Write-Host ""
Read-Host "Press Enter to exit"

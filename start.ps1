#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Starts the Agent Availability Monitor application
.DESCRIPTION
    This script starts the Python application with proper error handling
    and environment validation.
#>

Write-Host "🚀 Starting Agent Availability Monitor..." -ForegroundColor Green
Write-Host ""

# Check if Python is available
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.8+ and add it to PATH" -ForegroundColor Red
    exit 1
}

# Check if requirements are installed
if (-not (Test-Path "venv") -and -not (Test-Path "env")) {
    Write-Host "⚠️  No virtual environment found. Installing dependencies..." -ForegroundColor Yellow
    try {
        pip install -r requirements.txt
        Write-Host "✅ Dependencies installed" -ForegroundColor Green
    } catch {
        Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
        exit 1
    }
}

# Check if .env file exists
if (-not (Test-Path ".env")) {
    Write-Host "⚠️  .env file not found. Please copy env.example to .env and configure it" -ForegroundColor Yellow
    Write-Host "   cp env.example .env" -ForegroundColor Cyan
    exit 1
}

Write-Host "✅ Environment configured" -ForegroundColor Green
Write-Host ""
Write-Host "Starting application..." -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
Write-Host ""

# Start the application
try {
    python app.py
} catch {
    Write-Host "❌ Application failed to start: $_" -ForegroundColor Red
    exit 1
}

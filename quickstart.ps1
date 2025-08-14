#!/usr/bin/env pwsh
<#
.SYNOPSIS
    Quick start script for BlueRock Agent Availability Monitor
.DESCRIPTION
    This script automatically sets up your environment and starts the application
    with your specific BlueRock and Slack configuration.
#>

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "BlueRock Agent Availability Monitor" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Setting up your environment..." -ForegroundColor Yellow
Write-Host ""

# Create .env file with your credentials
$envContent = @"
# BlueRock Communicator API Configuration
COMMUNICATOR_BASE_URL=https://api.1bluerock.com/v2
QUEUE_NAME=A_Deudas_libres
COMMUNICATOR_TOKEN=3551-d396b935d266baef848d3685d2b8132d

# Polling Configuration
POLL_SECONDS=20
STARTUP_NOTIFY=false

# Slack Configuration
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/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

# Application Configuration
# Use PORT=10000 for Render.com free tier, PORT=8080 for local development
PORT=10000
LOG_LEVEL=INFO
"@

$envContent | Out-File -FilePath ".env" -Encoding UTF8
Write-Host "✅ .env file created with your credentials" -ForegroundColor Green
Write-Host ""

# Install dependencies
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
try {
    pip install -r requirements.txt
    Write-Host "✅ Dependencies installed successfully" -ForegroundColor Green
    Write-Host ""
    
    Write-Host "🚀 Starting Agent Availability Monitor..." -ForegroundColor Green
    Write-Host ""
    Write-Host "The application will:" -ForegroundColor White
    Write-Host "- Poll BlueRock API every 20 seconds" -ForegroundColor White
    Write-Host "- Monitor queue: A_Deudas_libres" -ForegroundColor White
    Write-Host "- Send Slack notifications on changes" -ForegroundColor White
    Write-Host "- Provide health endpoint at /healthz" -ForegroundColor White
    Write-Host "- Listen on port 10000 (Render.com compatible)" -ForegroundColor White
    Write-Host ""
    Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
    Write-Host ""
    
    # Start the application
    python app.py
    
} catch {
    Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
    Write-Host "Please check your Python installation" -ForegroundColor Red
    Read-Host "Press Enter to continue"
}

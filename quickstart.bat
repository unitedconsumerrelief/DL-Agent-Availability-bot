@echo off
echo ========================================
echo BlueRock Agent Availability Monitor
echo ========================================
echo.
echo Setting up your environment...
echo.

REM Create .env file with your credentials
echo # BlueRock Communicator API Configuration > .env
echo COMMUNICATOR_BASE_URL=https://api.1bluerock.com/v2 >> .env
echo QUEUE_NAME=A_Deudas_libres >> .env
echo COMMUNICATOR_TOKEN=3551-d396b935d266baef848d3685d2b8132d >> .env
echo. >> .env
echo # Polling Configuration >> .env
echo POLL_SECONDS=20 >> .env
echo STARTUP_NOTIFY=false >> .env
echo. >> .env
echo # Slack Configuration >> .env
echo SLACK_WEBHOOK_URL=https://hooks.slack.com/services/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 >> .env
echo. >> .env
echo # Application Configuration >> .env
echo # Use PORT=10000 for Render.com free tier, PORT=8080 for local development >> .env
echo PORT=10000 >> .env
echo LOG_LEVEL=INFO >> .env

echo ✅ .env file created with your credentials
echo.

REM Install dependencies
echo Installing Python dependencies...
pip install -r requirements.txt

if %ERRORLEVEL% EQU 0 (
    echo ✅ Dependencies installed successfully
    echo.
    echo 🚀 Starting Agent Availability Monitor...
    echo.
    echo The application will:
    echo - Poll BlueRock API every 20 seconds
    echo - Monitor queue: A_Deudas_libres
    echo - Send Slack notifications on changes
    echo - Provide health endpoint at /healthz
    echo - Listen on port 10000 (Render.com compatible)
    echo.
    echo Press Ctrl+C to stop
    echo.
    python app.py
) else (
    echo ❌ Failed to install dependencies
    echo Please check your Python installation
    pause
)

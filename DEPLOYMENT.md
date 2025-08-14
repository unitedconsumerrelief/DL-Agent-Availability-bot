# Deployment Guide

This guide covers deploying the BlueRock Communicator → Slack Agent Availability Monitor to various platforms, with a focus on Render.com's **free tier**.

## 🚀 Render.com Free Tier Deployment (Recommended)

### Prerequisites
- GitHub repository with your code
- Render.com account (free)

### Deployment Steps

1. **Go to Render.com Dashboard**
   - Visit [render.com](https://render.com)
   - Sign in or create account

2. **Create New Web Service**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Select the repository

3. **Configure Service Settings**
   - **Name**: `agent-availability-monitor` (or your preferred name)
   - **Environment**: `Python 3`
   - **Region**: Choose closest to you
   - **Branch**: `main` (or your default branch)
   - **Root Directory**: Leave empty (if code is in root)

4. **Build & Start Commands**
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`

5. **Environment Variables**
   Add these in the Render dashboard:
   ```
   COMMUNICATOR_TOKEN=3551-d396b935d266baef848d3685d2b8132d
   QUEUE_NAME=A_Deudas_libres
   COMMUNICATOR_BASE_URL=https://api.1bluerock.com/v2
   SLACK_WEBHOOK_URL=https://hooks.slack.com/services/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
   POLL_SECONDS=20
   STARTUP_NOTIFY=false
   LOG_LEVEL=INFO
   PORT=10000
   ```

6. **Deploy**
   - Click "Create Web Service"
   - Wait for build and deployment to complete
   - Your service will be available at `https://your-app-name.onrender.com`

### ⚠️ Important Notes for Free Tier

- **No render.yaml required** - Configure everything through the dashboard
- **Single process** - Both polling and HTTP endpoints run in one process
- **No persistent storage** - State is maintained in memory
- **No paid add-ons** - Uses only free tier features
- **Auto-sleep** - Free tier services sleep after 15 minutes of inactivity
- **Port 10000** - Render free tier uses this port by default

### Free Tier Limitations & Solutions

| Limitation | Solution |
|------------|----------|
| 15-minute sleep after inactivity | Service wakes up when accessed via HTTP |
| No persistent storage | State maintained in memory (resets on restart) |
| Single process requirement | Flask + background thread in same process |
| No cron jobs | Continuous polling in background thread |

## Local Development

### Prerequisites
- Python 3.11+
- pip

### Setup
```bash
# Clone the repository
git clone <your-repo>
cd Agent_Availability_Checker

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp env.example .env
# Edit .env with your actual values
```

**Your Configuration:**
```bash
COMMUNICATOR_BASE_URL=https://api.1bluerock.com/v2
QUEUE_NAME=A_Deudas_libres
COMMUNICATOR_TOKEN=3551-d396b935d266baef848d3685d2b8132d
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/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
```

### Windows Users
Use the provided scripts:
- `start.bat` - Simple batch file
- `start.ps1` - PowerShell script with validation
- `quickstart.bat` - Automatic setup and start

## Docker Deployment

### Local Docker
```bash
# Build image
docker build -t agent-availability-monitor .

# Run with environment file
docker run -d \
  --name agent-monitor \
  --env-file .env \
  -p 8080:8080 \
  agent-availability-monitor

# Check logs
docker logs agent-monitor

# Stop container
docker stop agent-monitor
```

### Docker Compose
```bash
docker-compose up -d
```

## Heroku Deployment

### 1. Install Heroku CLI
```bash
# macOS
brew install heroku/brew/heroku

# Windows
# Download from https://devcenter.heroku.com/articles/heroku-cli
```

### 2. Login and Create App
```bash
heroku login
heroku create your-app-name
```

### 3. Set Environment Variables
```bash
heroku config:set COMMUNICATOR_TOKEN=3551-d396b935d266baef848d3685d2b8132d
heroku config:set QUEUE_NAME=A_Deudas_libres
heroku config:set SLACK_WEBHOOK_URL=https://hooks.slack.com/services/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
heroku config:set POLL_SECONDS=20
```

### 4. Deploy
```bash
git push heroku main
```

## Railway Deployment

### 1. Connect Repository
1. Go to [Railway.app](https://railway.app)
2. Click "New Project" → "Deploy from GitHub repo"
3. Select your repository

### 2. Configure
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `python app.py`

### 3. Environment Variables
Add the same environment variables as Render.com

### 4. Deploy
Railway will automatically deploy on git push.

## Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `COMMUNICATOR_TOKEN` | ✅ | - | BlueRock API Bearer token: `3551-d396b935d266baef848d3685d2b8132d` |
| `QUEUE_NAME` | ❌ | `A_Deudas_libres` | Queue to monitor |
| `COMMUNICATOR_BASE_URL` | ❌ | `https://api.1bluerock.com/v2` | API base URL |
| `POLL_SECONDS` | ❌ | `20` | Polling interval |
| `STARTUP_NOTIFY` | ❌ | `false` | Send startup message |
| `SLACK_WEBHOOK_URL` | ✅ | - | Slack webhook URL: `https://hooks.slack.com/services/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` |
| `PORT` | ❌ | `8080` | Application port (use `10000` for Render) |
| `LOG_LEVEL` | ❌ | `INFO` | Logging level |

## Health Checks

All deployment platforms support health checks via the `/healthz` endpoint:

```bash
curl https://your-app.herokuapp.com/healthz
```

Expected response:
```json
{
  "status": "ok",
  "queue": "A_Deudas_libres",
  "last_value": 5
}
```

## Monitoring

### Logs
- **Render**: Dashboard → Logs tab
- **Heroku**: `heroku logs --tail`
- **Docker**: `docker logs container-name`
- **Local**: Console output

### Metrics
- Health endpoint response time
- API polling success rate
- Slack message delivery status

## Troubleshooting

### Common Issues

1. **"Missing COMMUNICATOR_TOKEN"**
   - Check your `.env` file has the correct token: `3551-d396b935d266baef848d3685d2b8132d`

2. **"No Slack configuration present"**
   - Verify `SLACK_WEBHOOK_URL` is set to: `https://hooks.slack.com/services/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`

3. **API authentication errors**
   - Verify your Bearer token is correct: `3551-d396b935d266baef848d3685d2b8132d`
   - Check token permissions for the A_Deudas_libres queue

4. **Slack messages not sending**
   - Check webhook URL permissions
   - Verify the webhook is active in your Slack workspace

5. **Render deployment issues**
   - Ensure `PORT=10000` is set in environment variables
   - Check build logs for dependency installation errors
   - Verify all required environment variables are set
   - Check that service type is "Web Service" (not "Background Worker")

6. **Service sleeping on Render free tier**
   - This is normal behavior for free tier
   - Service wakes up when accessed via HTTP
   - Consider upgrading to paid plan for 24/7 operation

### Support
- Check application logs
- Verify environment configuration
- Test endpoints manually
- Review platform-specific documentation

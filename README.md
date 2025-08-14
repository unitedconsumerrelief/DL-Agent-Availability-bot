# BlueRock Communicator → Slack Agent Availability Monitor

A Python 3.11+ service that monitors BlueRock Communicator's `agentsavailable` endpoint for the "A_Deudas_libres" queue and sends Slack notifications when the available agent count changes.

## 🎯 Project Overview

This service continuously polls the BlueRock Communicator API to detect changes in agent availability and sends real-time notifications to Slack via Incoming Webhook. It's designed for production deployment on Render.com's **free tier** as a single-process web service.

## ✨ Features

- 🔍 **Real-time Monitoring**: Polls BlueRock API every 20 seconds (configurable)
- 📊 **Change Detection**: Only sends Slack notifications when agent count changes
- 📢 **Slack Integration**: Uses Incoming Webhook for reliable message delivery
- 🏥 **Health Monitoring**: `/healthz` endpoint for external monitoring
- 🐳 **Container Ready**: Docker support for easy deployment
- 🔄 **Configurable**: Environment-based configuration
- 🚀 **Production Ready**: Error handling, retries, and structured logging
- 💰 **Free Tier Compatible**: Designed for Render.com free tier deployment

## 🚀 Quick Start

### 1. Clone and Setup

```bash
git clone <your-repo>
cd Agent_Availability_Checker
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

Copy `env.example` to `.env` and fill in your values:

```bash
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

### 4. Run Locally

```bash
python app.py
```

The app will start polling the BlueRock API every 20 seconds and send Slack notifications when agent counts change.

## 🚀 Render.com Free Tier Deployment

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

## ⚙️ Configuration

### Required Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `COMMUNICATOR_TOKEN` | BlueRock API Bearer token | `3551-d396b935d266baef848d3685d2b8132d` |
| `QUEUE_NAME` | Queue to monitor | `A_Deudas_libres` |
| `SLACK_WEBHOOK_URL` | Slack Incoming Webhook URL | `https://hooks.slack.com/services/...` |

### Optional Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `COMMUNICATOR_BASE_URL` | BlueRock API base URL | `https://api.1bluerock.com/v2` |
| `POLL_SECONDS` | Polling interval in seconds | `20` |
| `STARTUP_NOTIFY` | Send startup message to Slack | `false` |
| `PORT` | Application port | `8080` (use `10000` for Render) |
| `LOG_LEVEL` | Logging level | `INFO` |

## 📡 API Endpoints

- **`/`** - Basic app information
- **`/healthz`** - Health check endpoint returning current status

### Health Endpoint Response

```json
{
  "status": "ok",
  "queue": "A_Deudas_libres",
  "last_value": 5
}
```

## 📢 Slack Message Examples

- **Increase**: "⬆️ A_Deudas_libres available agents changed: 7 (+2 from 5)"
- **Decrease**: "⬇️ A_Deudas_libres available agents changed: 0 (-3 from 3)"
- **Startup** (if enabled): "🟢 Agent Availability bot started. Monitoring A_Deudas_libres every 20s."

## 🐳 Docker Deployment (Alternative)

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
```

### Docker Compose

```bash
docker-compose up -d
```

## 🏗️ Architecture

The application consists of:

1. **Single Process**: Flask web server + background polling thread
2. **Poller Thread**: Continuously polls the BlueRock API
3. **Slack Integration**: Handles message sending via Incoming Webhook
4. **HTTP Client**: Resilient HTTP client with retry logic and timeouts

**Free Tier Optimization**: Both the web server and polling run in the same process, making it perfect for Render's free tier constraints.

## 🔧 BlueRock API Integration

- **Endpoint**: `GET /v2/queue/A_Deudas_libres/agentsavailable`
- **Authentication**: Bearer token in Authorization header
- **Response Format**: `{ "success": 1, "response": { "available": 0 } }`
- **Value Handling**: Robustly parses both integer and string values
- **Error Handling**: Graceful handling of API errors with retry logic

## 🛡️ Error Handling

- **API Errors**: Logged but don't stop the polling loop
- **Slack Errors**: Logged but don't affect API monitoring
- **Network Issues**: Automatic retries with exponential backoff
- **Invalid JSON**: Graceful handling of unexpected API responses

## 📝 Logging

Structured logging with configurable levels:
- `INFO`: Normal operations and value changes
- `DEBUG`: Detailed polling information
- `ERROR`: API and Slack errors
- `WARNING`: Configuration issues

## 🔒 Security Features

- Non-root Docker user
- Environment variable configuration (no hardcoded secrets)
- HTTP timeouts and retry limits
- Secure token handling

## 📊 Monitoring

- Health endpoint for external monitoring
- Structured logging for log aggregation
- Docker health checks
- Graceful error handling

## 🧪 Testing

Run the test suite to verify functionality:

```bash
python test_app.py
```

## 🚨 Troubleshooting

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

### Debug Mode

Set `LOG_LEVEL=DEBUG` to see detailed polling information.

## 📋 Acceptance Criteria Status

- ✅ **Runs on Render free tier with no render.yaml** - Manual dashboard configuration
- ✅ **No paid add-ons required** - Uses only free tier features
- ✅ **Single process handles both polling and HTTP** - Optimized architecture
- ✅ **Slack pings only when agent count changes** - Smart change detection
- ✅ **Runs with .env populated as above** - All credentials configured
- ✅ **/healthz shows correct queue and last_value** - Health endpoint implemented
- ✅ **Handles API errors without stopping** - Robust error handling
- ✅ **Docker-ready** - Dockerfile and docker-compose included

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

[Your License Here]

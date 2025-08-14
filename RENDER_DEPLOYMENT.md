# Render.com Free Tier Deployment Guide

This guide covers deploying the BlueRock Agent Availability Monitor to Render.com's **free tier** without requiring a `render.yaml` file or paid plan.

## 🎯 Free Tier Requirements

✅ **Single Process**: Flask web server + background polling thread  
✅ **No Persistent Storage**: State maintained in memory  
✅ **No Paid Add-ons**: Uses only free tier features  
✅ **Web Service Type**: Not background worker or cron job  
✅ **Manual Configuration**: Through Render dashboard  

## 🚀 Step-by-Step Deployment

### 1. Prepare Your Repository

Ensure your GitHub repository contains:
- `app.py` - Main application
- `requirements.txt` - Python dependencies
- `env.example` - Configuration template
- `README.md` - Documentation

### 2. Access Render.com

1. Go to [render.com](https://render.com)
2. Sign in or create account
3. Click "New +" → "Web Service"

### 3. Connect Repository

1. **Connect**: Link your GitHub account
2. **Select Repository**: Choose your agent availability monitor repo
3. **Auto-Deploy**: Enable automatic deployments on push

### 4. Configure Service

| Setting | Value |
|---------|-------|
| **Name** | `agent-availability-monitor` |
| **Environment** | `Python 3` |
| **Region** | Choose closest to you |
| **Branch** | `main` (or your default) |
| **Root Directory** | Leave empty |

### 5. Build & Start Commands

| Command Type | Command |
|--------------|---------|
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `python app.py` |

### 6. Environment Variables

Add these in the Render dashboard:

```bash
COMMUNICATOR_TOKEN=3551-d396b935d266baef848d3685d2b8132d
QUEUE_NAME=A_Deudas_libres
COMMUNICATOR_BASE_URL=https://api.1bluerock.com/v2
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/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
POLL_SECONDS=20
STARTUP_NOTIFY=false
LOG_LEVEL=INFO
PORT=10000
```

### 7. Deploy

1. Click "Create Web Service"
2. Wait for build completion
3. Service will be available at `https://your-app-name.onrender.com`

## ⚠️ Free Tier Limitations

| Limitation | Impact | Solution |
|------------|--------|----------|
| **15-minute sleep** | Service sleeps after inactivity | Wakes up when accessed via HTTP |
| **No persistent storage** | State resets on restart | State maintained in memory |
| **Single process** | Must handle both web + polling | Flask + background thread |
| **No cron jobs** | Can't use scheduled tasks | Continuous polling in thread |

## 🔧 Configuration Details

### Port Configuration
- **Local Development**: `PORT=8080`
- **Render Free Tier**: `PORT=10000`
- **Application**: Listens on `0.0.0.0` for all interfaces

### Process Architecture
```
Single Process
├── Flask Web Server (main thread)
│   ├── / endpoint (app info)
│   └── /healthz endpoint (health check)
└── Background Polling Thread
    ├── BlueRock API polling
    └── Slack notifications
```

## 📊 Monitoring & Health

### Health Endpoint
```bash
curl https://your-app-name.onrender.com/healthz
```

Expected response:
```json
{
  "status": "ok",
  "queue": "A_Deudas_libres",
  "last_value": 5
}
```

### App Info Endpoint
```bash
curl https://your-app-name.onrender.com/
```

Expected response:
```json
{
  "app": "agent-availability-bot",
  "queue": "A_Deudas_libres"
}
```

## 🚨 Troubleshooting

### Common Issues

1. **Build Fails**
   - Check `requirements.txt` has correct dependencies
   - Verify Python version compatibility
   - Check build logs for specific errors

2. **Service Won't Start**
   - Verify `PORT=10000` is set
   - Check all required environment variables
   - Review startup logs

3. **Service Sleeping**
   - Normal behavior for free tier
   - Access any endpoint to wake up
   - Consider upgrading for 24/7 operation

4. **Slack Notifications Not Working**
   - Verify webhook URL is correct
   - Check webhook permissions
   - Review application logs

### Debug Steps

1. **Check Logs**
   - Render Dashboard → Your Service → Logs
   - Look for error messages
   - Verify environment variables

2. **Test Endpoints**
   - Visit `/` endpoint
   - Check `/healthz` response
   - Verify service is responding

3. **Environment Variables**
   - Verify all required vars are set
   - Check for typos in values
   - Ensure no extra spaces

## 🔄 Updates & Maintenance

### Automatic Deployments
- Enable auto-deploy in Render settings
- Push to main branch triggers deployment
- Monitor build logs for issues

### Manual Updates
1. Update code in GitHub
2. Push to main branch
3. Render automatically rebuilds and deploys
4. Monitor deployment status

### Environment Variable Changes
1. Update in Render dashboard
2. Service automatically restarts
3. New values take effect immediately

## 💰 Cost Considerations

### Free Tier
- **Cost**: $0/month
- **Limitations**: 15-minute sleep, no persistent storage
- **Suitable for**: Development, testing, low-traffic monitoring

### Paid Plans
- **Starter**: $7/month
- **Standard**: $25/month
- **Benefits**: 24/7 operation, persistent storage, custom domains

## ✅ Deployment Checklist

- [ ] GitHub repository prepared
- [ ] Render.com account created
- [ ] Web Service created (not Background Worker)
- [ ] Repository connected
- [ ] Build command: `pip install -r requirements.txt`
- [ ] Start command: `python app.py`
- [ ] All environment variables set
- [ ] Service deployed successfully
- [ ] Health endpoint responding
- [ ] Slack notifications working
- [ ] BlueRock API polling active

## 🆘 Support

- **Render Documentation**: [docs.render.com](https://docs.render.com)
- **Service Logs**: Check in Render dashboard
- **Build Logs**: Review deployment process
- **Health Checks**: Test `/healthz` endpoint

---

**Note**: This deployment method is specifically designed for Render.com's free tier and doesn't require any configuration files or paid add-ons. The application runs as a single-process web service that handles both HTTP endpoints and background polling.

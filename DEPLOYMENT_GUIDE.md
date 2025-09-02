# Render Deployment Guide - LLM Scoring API

## 🚀 Quick Deployment Summary

Your LLM Scoring API service is ready for deployment to Render with all configuration files prepared:

- ✅ **Dockerfile**: Optimized Python 3.11 container
- ✅ **render.yaml**: Production configuration 
- ✅ **runtime.txt**: Python version specification
- ✅ **.dockerignore**: Build optimization
- ✅ **requirements.txt**: All dependencies included

## 🔗 Manual Deployment via Render Dashboard

### Step 1: Connect Repository to Render

1. **Go to [Render Dashboard](https://dashboard.render.com)**
2. **Click "New +" → "Web Service"**
3. **Connect your Git repository** (if not already connected)
   - GitHub: Connect to your account and select this repository
   - GitLab/Bitbucket: Follow similar process

### Step 2: Configure Service

Use these exact settings in the deployment form:

| Field | Value |
|-------|-------|
| **Name** | `llm-scoring-api` |
| **Region** | `Oregon (US West)` |
| **Branch** | `main` |
| **Runtime** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| **Plan** | `Standard` (or `Starter` for testing) |

### Step 3: Environment Variables

Add these **required** environment variables in the Render dashboard:

#### Essential Keys (REQUIRED)
```bash
PORTKEY_API_KEY=your_portkey_api_key_here
LANGFUSE_PUBLIC_KEY=your_langfuse_public_key_here  
LANGFUSE_SECRET_KEY=your_langfuse_secret_key_here
OPENAI_API_KEY=your_openai_api_key_here
```

#### Production Configuration (RECOMMENDED)
```bash
MAX_CONCURRENT_LLM_CALLS=50
DEFAULT_MODEL=gpt-4o-mini
TEMPERATURE=0.2
PROMPT_LABEL=production
LANGFUSE_HOST=https://us.cloud.langfuse.com
```

### Step 4: Advanced Settings

- **Health Check Path**: `/health`
- **Auto-Deploy**: ✅ Enable (deploys on every push to main)

## 🔑 Environment Variables Guide

### Required Keys

1. **PORTKEY_API_KEY**
   - Get from: [Portkey Dashboard](https://app.portkey.ai/)
   - Purpose: LLM gateway authentication

2. **LANGFUSE_PUBLIC_KEY** & **LANGFUSE_SECRET_KEY**
   - Get from: [Langfuse Dashboard](https://langfuse.com/) → Project Settings
   - Purpose: Prompt management and observability

3. **OPENAI_API_KEY** 
   - Get from: [OpenAI Platform](https://platform.openai.com/api-keys)
   - Purpose: LLM model access (if using OpenAI)

### Optional Configuration

- `MAX_CONCURRENT_LLM_CALLS=50` - Rate limiting (default: 100)
- `DEFAULT_MODEL=gpt-4o-mini` - Default LLM model
- `TEMPERATURE=0.2` - Model creativity (0.0-1.0)  
- `PROMPT_LABEL=production` - Langfuse prompt version

## 🏗️ Alternative: Using render.yaml

If you prefer Infrastructure as Code:

1. **Push the render.yaml** to your repository (already done ✅)
2. **In Render Dashboard**: New → Blueprint
3. **Select repository** and it will automatically use render.yaml
4. **Add environment variables** as listed above

## 🩺 Health Check & Testing

Once deployed, your service will be available at:
```
https://llm-scoring-api.onrender.com
```

### Test Endpoints

**Health Check:**
```bash
curl https://llm-scoring-api.onrender.com/health
```

**API Documentation:**
```
https://llm-scoring-api.onrender.com/docs
```

**Sample Job Scoring Request:**
```bash
curl -X POST "https://llm-scoring-api.onrender.com/score-jobs" \
  -H "Content-Type: application/json" \
  -d '{
    "scoring_prompt": "Rate jobs based on remote work flexibility",
    "jobs": [
      {"id": "1", "title": "Remote Python Developer", "location": "Remote"},
      {"id": "2", "title": "On-site Manager", "location": "New York, NY"}
    ],
    "positive_examples": ["Fully remote positions", "Work from anywhere"],
    "negative_examples": ["Must be in office", "On-site required"]
  }'
```

## 📊 Monitoring & Logs

- **Render Logs**: Available in dashboard under your service
- **Langfuse Traces**: Monitor LLM calls at [langfuse.com](https://langfuse.com)
- **Health Monitoring**: Automatic health checks at `/health`

## 🚨 Troubleshooting

### Common Issues

1. **Build Fails**: Check Python version in runtime.txt matches requirements
2. **Health Check Fails**: Verify `/health` endpoint responds with 200 status
3. **LLM Calls Fail**: Verify all API keys are correctly set
4. **Prompt Not Found**: Check LANGFUSE_PUBLIC_KEY and prompt ID exists

### Getting Help

- **Render Logs**: Check build and runtime logs in dashboard
- **Service Status**: Monitor service health and performance metrics
- **API Docs**: Use `/docs` endpoint for interactive API testing

## ✅ Production Checklist

- [ ] All environment variables configured
- [ ] Health check endpoint responding
- [ ] API documentation accessible at `/docs`
- [ ] Sample request returns valid scores (1.0-10.0 range)
- [ ] Langfuse traces appearing in dashboard
- [ ] Service auto-deploys on Git pushes

---

**Service Configuration:**
- 🐍 Python 3.11
- 🚀 FastAPI with async support
- 🎯 Job scoring with concurrent processing
- 📈 Performance monitoring via Langfuse
- 🔄 Automatic health checks and restarts
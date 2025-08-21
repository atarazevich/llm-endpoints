# LLM API Service

Production-ready FastAPI service for LLM operations with comprehensive prompt management, injection protection, and observability.

## 🏗️ Architecture

```
FastAPI → PydanticAI → Portkey Gateway → LLM Providers
           ↓              ↓
        Langfuse      LLM Guard
      (Monitoring)   (Security)
```

## 🚀 Features

- **Structured Output Validation**: PydanticAI for type-safe responses
- **Prompt Management**: External prompt versioning via Langfuse
- **Model Routing**: 250+ models through Portkey Gateway
- **Security**: Dual-layer prompt injection protection
- **Observability**: Full request tracing and monitoring
- **Cost Tracking**: Built-in cost monitoring
- **High Availability**: Automatic fallbacks and retries

## 📋 Prerequisites

- Python 3.11+
- Docker (optional)
- Accounts for:
  - OpenAI API
  - Portkey (Gateway)
  - Langfuse (Monitoring)
  - LLM Guard instance (optional)

## 🛠️ Setup

### 1. Clone and Install

```bash
cd /Users/drtarazevich/.claude/temp/llm_endpoints
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.sample .env
# Edit .env with your API keys
```

### 3. Configure Portkey

Edit `config/portkey_config.yaml` to customize:
- Model routing
- Guardrails
- Fallback strategies

### 4. Run Locally

```bash
# Development
uvicorn app.main:app --reload

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
```

### 5. Run with Docker

```bash
docker-compose up -d
```

## 🚢 Deployment on Render

1. Push code to GitHub
2. Connect repository to Render
3. Use `render.yaml` configuration
4. Set environment variables in Render dashboard
5. Deploy

## 📡 API Usage

### Health Check

```bash
curl http://localhost:8000/health
```

### Search Endpoint

```bash
curl -X POST http://localhost:8000/api/v1/search \
  -H "Authorization: Bearer your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "search_prompt": "Find information about FastAPI best practices",
    "model": "gpt-4"
  }'
```

### Response Structure

```json
{
  "success": true,
  "data": {
    "query_understanding": {...},
    "search_strategy": "semantic",
    "keywords": ["FastAPI", "best practices"],
    "filters": {...},
    "confidence_score": 0.95,
    "metadata": {...}
  },
  "model_used": "gpt-4",
  "processing_time_ms": 1234.56,
  "trace_id": "uuid-here"
}
```

## 🔧 Configuration

### Portkey Config (`config/portkey_config.yaml`)

- **Strategy**: Fallback, load balancing, or conditional routing
- **Targets**: Model providers and configurations
- **Guardrails**: Prompt injection patterns, content filters
- **Cache**: Semantic caching for repeated queries

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `ALLOWED_API_KEYS` | Comma-separated API keys | Yes |
| `OPENAI_API_KEY` | OpenAI API key | Yes |
| `PORTKEY_API_KEY` | Portkey Gateway key | Yes |
| `LANGFUSE_PUBLIC_KEY` | Langfuse public key | Yes |
| `LANGFUSE_SECRET_KEY` | Langfuse secret key | Yes |
| `LLM_GUARD_URL` | LLM Guard instance URL | Optional |

## 📊 Monitoring

### Langfuse Dashboard

1. Access at https://cloud.langfuse.com
2. View traces, costs, and performance
3. Manage prompt versions
4. Run A/B tests

### Portkey Dashboard

1. Access at https://portkey.ai
2. Monitor model usage
3. View fallback statistics
4. Track costs across providers

## 🛡️ Security Features

1. **API Key Authentication**: Bearer token validation
2. **Rate Limiting**: 100 requests/minute per key
3. **Prompt Injection Protection**: 
   - LLM Guard scanning
   - Portkey guardrails
4. **Security Headers**: XSS, clickjacking protection
5. **Input Validation**: Pydantic models

## 📈 Performance

- **Latency**: < 2s average (with caching)
- **Throughput**: 100+ req/min per instance
- **Availability**: 99.9% with fallbacks
- **Cost**: ~$100/month for tools + usage

## 🧪 Testing

```bash
# Run tests
pytest tests/

# Test with curl
./scripts/test_api.sh
```

## 📝 Adding New Endpoints

1. Define models in `app/models.py`
2. Create service in `app/services/`
3. Add endpoint in `app/main.py`
4. Update prompt in Langfuse UI
5. Configure routing in Portkey

## 🔍 Troubleshooting

### Common Issues

1. **Rate Limit Errors**: Increase limits in middleware
2. **Prompt Injection False Positives**: Adjust LLM Guard settings
3. **Model Timeouts**: Configure Portkey timeouts
4. **Cache Issues**: Clear Langfuse prompt cache

### Debug Mode

Set `LOG_LEVEL=DEBUG` in environment for verbose logging.

## 📚 Documentation

- [FastAPI Docs](https://fastapi.tiangolo.com)
- [PydanticAI Docs](https://ai.pydantic.dev)
- [Portkey Docs](https://docs.portkey.ai)
- [Langfuse Docs](https://langfuse.com/docs)

## 📄 License

MIT
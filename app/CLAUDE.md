# Application Layer Architecture

## 🎯 FastAPI Application Requirements

### Endpoint Design
**Main Search Endpoint** (`/api/v1/search`):
- Receives: `search_prompt` (string), optional `model` parameter
- Authentication: Bearer token (API key) required
- Validation: Prompt injection check BEFORE LLM call
- Processing: System prompt from Langfuse → LLM via Portkey
- Returns: Complex structured JSON (validated by Pydantic)

### Application Lifecycle
- **Startup**: Initialize services once (singleton pattern)
- **Shutdown**: Graceful cleanup (close HTTP clients)
- **Health Check**: `/health` endpoint for Render monitoring

## 🏗️ Architectural Patterns

### Dependency Injection
```python
api_key: str = Depends(verify_api_key)
```
- API key verification as dependency
- Reusable across endpoints
- Clean separation from business logic

### Global Service Instances
- Services initialized at startup (lifespan context)
- Shared across requests (thread-safe)
- Avoids repeated initialization overhead

### Exception Handling Hierarchy
1. HTTPException → Specific error responses
2. General Exception → Generic 500 with logging
3. Always include trace_id for debugging

## ⚠️ Critical Constraints

### From User Requirements
- **NO business logic in endpoints** - Only orchestration
- **NO direct service instantiation** - Use lifespan context
- **MUST check API keys** against `.env` list

### Error Response Format
Always return `ErrorResponse` model with:
- `error`: Human-readable message
- `detail`: Technical details (optional)
- `trace_id`: For log correlation

## 📝 Implementation Notes

### Middleware Stack Order (Important!)
1. RequestLoggingMiddleware (outermost - logs everything)
2. SecurityHeadersMiddleware (adds headers to response)
3. RateLimitMiddleware (innermost - blocks before processing)

Order matters: Logging sees all, rate limit blocks early.

### Service Initialization Pattern
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize once at startup
    global llm_service, guard_service
    llm_service = LLMService()
    guard_service = LLMGuardService()
    yield
    # Cleanup at shutdown
    await guard_service.client.aclose()
```

### Authentication Flow
1. Extract Bearer token from Authorization header
2. Compare against comma-separated list in `ALLOWED_API_KEYS`
3. Use API key as user_id for tracing/analytics
4. Return 403 if invalid, not 401 (no login prompt)

## 🚫 Anti-patterns to Avoid

### DON'T:
- Create service instances per request
- Put configuration logic in main.py
- Return raw exceptions to client
- Skip trace_id in error responses
- Use synchronous operations in handlers

### DO:
- Use async/await throughout
- Delegate to service layer immediately
- Include trace_id in all responses
- Log errors before returning to client
- Keep endpoints thin (< 20 lines)

## 📊 Performance Considerations

### Request Flow Optimization
1. API key check (fast fail)
2. Prompt injection check (fail before expensive LLM)
3. LLM processing (most expensive)
4. Response validation (Pydantic automatic)

### Concurrency Settings
- Uvicorn workers: 2 (for Render standard plan)
- Async throughout (no blocking I/O)
- Connection pooling in HTTP clients

## 🔍 Debugging Support

### Logging Strategy
- INFO: Request/response summary
- WARNING: Rate limits, injection attempts
- ERROR: Exceptions with full context
- DEBUG: Detailed service operations

### Trace Correlation
Every request gets trace_id for:
- Langfuse dashboard lookup
- Log aggregation
- Error investigation
- Performance analysis
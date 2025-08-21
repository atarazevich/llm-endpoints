# Middleware Layer Security

## 🎯 Security Requirements

### User's Security Mandate
- **Prompt injection prevention**: Primary concern
- **API key authentication**: Required for all requests
- **Rate limiting**: Prevent abuse (100 req/min chosen)
- **Production-ready security**: No shortcuts

## 🏗️ Middleware Stack Architecture

### Execution Order (Critical!)
```
Request → RequestLogging → SecurityHeaders → RateLimit → Application
Response ← RequestLogging ← SecurityHeaders ← RateLimit ← Application
```

**Why this order matters**:
1. **Logging first**: Captures everything, even blocked requests
2. **Security headers**: Applied to all responses
3. **Rate limit last**: Blocks before expensive processing

## ⚠️ Middleware Implementations

### RateLimitMiddleware
**Purpose**: Prevent API abuse and cost overruns

**Implementation Details**:
- **100 requests/minute** per API key (user's scale: thousands/day)
- Sliding window algorithm
- Tracks by API key (authenticated) or IP (fallback)
- Returns 429 status when exceeded

**Critical Decisions**:
- Rate limit by API key, not IP (multiple users behind NAT)
- In-memory tracking (okay for single instance)
- Clean old entries to prevent memory leak

### SecurityHeadersMiddleware
**Purpose**: Prevent common web vulnerabilities

**Headers Applied**:
- `X-Content-Type-Options: nosniff` - Prevent MIME sniffing
- `X-Frame-Options: DENY` - Prevent clickjacking
- `X-XSS-Protection: 1; mode=block` - XSS protection
- `Strict-Transport-Security` - Force HTTPS

**Note**: These are defense-in-depth, API clients may ignore

### RequestLoggingMiddleware
**Purpose**: Observability and debugging

**Captures**:
- Request method and path
- Response status code
- Processing time
- Added as `X-Process-Time` header

**Privacy**: Don't log request bodies (may contain secrets)

## 📝 Security Considerations

### Rate Limiting Strategy
**Why 100/minute?**
- User expects "thousands per day" = ~40-80/min average
- 100/min allows for bursts
- Prevents single client monopolizing service
- Within Render.com instance capabilities

### API Key Identification
```python
def _get_client_id(self, request: Request) -> str:
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        return auth_header[7:]
    return request.client.host  # Fallback to IP
```

### Memory Management
```python
# Clean old requests from tracking
self.request_counts[client_id] = [
    req_time for req_time in self.request_counts[client_id]
    if req_time > minute_ago
]
```
Prevents unbounded memory growth

## 🚫 Security Anti-patterns Avoided

### DON'T:
- Rate limit after authentication (too late)
- Log sensitive data (API keys, prompts)
- Trust client headers blindly
- Block legitimate traffic
- Use global rate limits (unfair)

### DO:
- Rate limit early in pipeline
- Return clear error messages
- Include retry-after headers
- Monitor rate limit hits
- Allow configuration per environment

## 📊 Performance Impact

### Middleware Overhead
- **Logging**: ~1ms (async, non-blocking)
- **Headers**: <0.1ms (simple addition)
- **Rate limiting**: ~0.5ms (in-memory lookup)
- **Total**: <2ms overhead

### Memory Usage
- Rate limit tracking: ~100 bytes per active client
- With 1000 clients: ~100KB memory
- Auto-cleanup prevents growth

## 🔍 Monitoring & Alerts

### Key Metrics
1. **Rate limit hits**: Potential abuse or scaling need
2. **Processing time**: Performance degradation
3. **Status codes**: Error rate tracking
4. **Client distribution**: Usage patterns

### Alert Thresholds
- Rate limit hits > 10/min from single client
- Average processing time > 2s
- 5xx errors > 1% of requests
- Memory usage > 80%

## 🔐 Additional Security Layers

### Beyond Middleware
Remember, middleware is just one layer:
1. **LLM Guard**: Prompt injection check (service layer)
2. **Portkey Guardrails**: Pattern blocking (gateway)
3. **Pydantic Validation**: Input sanitization (models)
4. **API Key Auth**: Access control (dependencies)

### Defense in Depth
Each layer catches different threats:
- Middleware: Rate limiting, headers
- Services: Injection detection
- Gateway: Content filtering
- Models: Data validation

## 🚨 Incident Response

### If Rate Limit Triggered
1. Check logs for client ID
2. Verify if legitimate traffic
3. Consider raising limits if needed
4. Block abusive clients at firewall

### If Security Headers Missing
1. Verify middleware order
2. Check response interceptors
3. Test with curl -I
4. Monitor in browser dev tools
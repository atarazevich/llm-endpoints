# Service Layer Architecture

## 🎯 Service Layer Principles

### Core Design Requirements (User Feedback)
**"NO high-level functions with low-level code"** - This drove the entire refactor:
- Each service has ONE responsibility
- High-level services only orchestrate
- Low-level services handle implementation details

### Service Hierarchy
```
LLMService (High-level orchestration)
    ↓
LLMOrchestrator (Workflow coordination)
    ↓
Specialized Services (Single responsibility):
- PortkeyClient (Gateway management)
- PromptManager (Langfuse integration)
- ModelSelector (Model routing logic)
- TraceManager (Observability)
- LLMGuardService (Security)
```

## 🏗️ Service Responsibilities

### LLMService (llm_service.py)
**ONLY orchestration, NO implementation**:
- Start/stop traces
- Call orchestrator
- Build response objects
- Handle top-level errors

### LLMOrchestrator (llm_orchestrator.py)
**Workflow coordination**:
- Get prompt → Select model → Create agent → Execute → Return
- NO direct API calls
- NO config management
- Delegates everything to specialists

### PortkeyClient (portkey_client.py)
**Gateway abstraction**:
- Manages Portkey configuration
- Provides OpenAI-compatible client
- Handles authentication headers
- Transforms YAML config to Portkey format

### PromptManager (prompt_manager.py)
**Prompt retrieval with caching**:
- 5-minute TTL cache (avoid Langfuse API abuse)
- Fallback prompts if Langfuse down
- Version management (production/latest/specific)

### ModelSelector (model_selector.py)
**Model routing decisions**:
- Maps enum to actual model names
- Determines default from config
- NO hardcoded model names

### TraceManager (trace_manager.py)
**Observability layer**:
- Manages trace lifecycle
- Integrates with Langfuse
- Tracks active traces
- Correlates errors with traces

### LLMGuardService (llm_guard.py)
**Security validation**:
- Async HTTP client with timeout (5s)
- Graceful degradation if service down
- Multiple scanner types
- Returns structured validation result

## ⚠️ Critical Implementation Details

### Async Patterns
```python
async with LLMGuardService() as guard:
    result = await guard.check_prompt_injection(prompt)
```
- All services use async/await
- HTTP clients properly closed
- No blocking operations

### Configuration Injection
Services receive config at initialization, NOT runtime:
```python
orchestrator = LLMOrchestrator(config)  # Config passed once
```

### Error Handling Philosophy
- Services log errors internally
- Raise exceptions for caller to handle
- Include context in exceptions
- Never swallow errors silently

## 📝 Service Integration Patterns

### Cache Strategy
- **PromptManager**: 5-min cache (prompts change rarely)
- **Portkey**: 1-hour semantic cache (reduce API costs)
- **No caching**: LLM Guard (security critical)

### Fallback Hierarchy
1. Primary model (GPT-4)
2. Secondary model (GPT-3.5-turbo)
3. Error if all fail
4. Prompts: Langfuse → Local fallback

### Timeout Configuration
- LLM Guard: 5 seconds (don't block on security)
- Portkey: 30 seconds (main operation)
- Overall request: 40 seconds (OpenAI limit is 45s)

## 🚫 Anti-patterns Avoided

### DON'T:
- Mix orchestration with implementation
- Create circular dependencies
- Share mutable state between services
- Hardcode external service URLs
- Skip resource cleanup

### DO:
- Keep services stateless when possible
- Use dependency injection
- Close HTTP clients properly
- Log at appropriate levels
- Include trace context

## 📊 Performance Optimizations

### Service Initialization
- Create once at startup (singleton)
- Reuse across requests
- Lazy initialization where appropriate

### Connection Management
- HTTP client pooling
- Keep-alive connections
- Proper timeout configuration

### Resource Usage
- Stream large responses
- Clean up after errors
- Monitor memory usage

## 🔍 Testing Considerations

### Service Testability
Each service testable in isolation:
```python
# Mock dependencies
mock_config = {...}
selector = ModelSelector(mock_config)
assert selector.select(ModelChoice.GPT4) == "gpt-4"
```

### Integration Points
- Langfuse can be mocked
- Portkey has test mode
- LLM Guard optional (degrades gracefully)

## 🔐 Security Notes

### API Key Management
- Never log full API keys
- Inject from environment only
- Validate at service boundaries

### Prompt Injection Defense
Two-layer approach:
1. LLM Guard (external service)
2. Portkey guardrails (gateway level)

If LLM Guard fails → Log but continue
If Portkey blocks → Request fails

### Data Sanitization
- Validate inputs with Pydantic
- Limit prompt length (2000 chars)
- Strip/trim user inputs
- Escape special characters
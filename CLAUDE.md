# LLM API Service - Project Context

## 🎯 Core Requirements

### Business Constraints
- **Budget**: $100/month for tools (Langfuse + Portkey)
- **Scale**: Hundreds to thousands of requests per day
- **Deployment**: Render.com platform
- **Team Size**: Single account sufficient, no multi-user requirements
- **Compliance**: No specific compliance requirements (GDPR, HIPAA not needed)

### Technical Requirements
- **Production-ready from start** - No MVP, must be robust
- **LLM Guard deployed** - User has instance at https://github.com/protectai/llm-guard
- **Two main endpoints**:
  1. GET endpoint: Receive string → Apply system prompt → Return structured JSON
  2. GET endpoint: Receive string + model name → Run LLM → Validate → Return

### Critical Features (User's 7 Requirements)
1. **Prompt Management**: External tool, not in code/repository
2. **Prompt Testing**: Test after updates for performance
3. **Monitoring**: Track LLM calls and outputs for anomalies
4. **Output Validation**: Structure and semantic validation
5. **Prompt Injection Prevention**: Active protection layer
6. **Cost Monitoring**: Track spending across providers
7. **Model Switching**: Easy model changes without code updates

## 🏗️ Architecture Decisions

### Tool Selection Rationale
**PydanticAI + Portkey + Langfuse** chosen because:
- PydanticAI: Strongest output validation, native FastAPI integration
- Portkey: Best model switching (250+ providers), automatic fallbacks
- Langfuse: Best prompt management UI with versioning

**Why NOT ell**: 
- Lacks external prompt management (everything in code)
- No built-in cost monitoring
- User preference for prompts outside repository

## ⚠️ User-Specified Restrictions

### Code Quality
- **NO config objects in code** - All configuration must be external
- **NO low-level code in high-level functions** - Strict separation of concerns
- **Clean architecture required** - Each class single responsibility

### Security
- **Dual-layer prompt injection protection**:
  1. LLM Guard service (already deployed by user)
  2. Portkey guardrails as backup
- **API key authentication mandatory**
- **Rate limiting required** (100 req/min chosen)

### Configuration
- **Prompts stored in Langfuse**, NOT Portkey
- **YAML files for Portkey config**, not JSON
- **Environment variables for secrets only**

## 📝 Important Nuances

### From User Feedback
- "Config object in code" was major concern - led to full refactor
- "High level function with low level code" - drove service layer design
- Production-ready means: monitoring, security, deployment configs from day 1

### Deployment Context
- Render.com specific optimizations included
- Docker support for local development
- Health checks required for production

### Cost Optimization
- Semantic caching enabled (1 hour TTL)
- Fallback to cheaper models on failure
- Request/response size limits to control costs

## 🚫 What NOT to Do
- Don't put prompts in code
- Don't hardcode API keys or configs
- Don't skip LLM Guard even if it's down (log and continue)
- Don't create monolithic service classes
- Don't forget trace IDs for debugging

## 📊 Success Metrics
- Latency: < 2s average (with caching)
- Availability: 99.9% (via fallbacks)
- Security: Zero prompt injections
- Cost: Stay under $100/month budget
# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

FastAPI-based LLM service for job scoring and other generation tasks with centralized prompt management through Langfuse and routing/monitoring through Portkey.

## Commands

### Environment Setup (using uv)
```bash
# Create virtual environment
uv venv

# Install dependencies
uv pip install -r requirements.txt

# Add new dependency
uv pip install <package>
# Then update requirements.txt manually
```

### Running the Service
```bash
# Development server with auto-reload
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production server
uv run python main.py

# Or simply
uv run uvicorn main:app --reload
```

### Testing
```bash
# Run endpoint tests
uv run python tests/test_endpoint.py

# Test health check
curl http://localhost:8000/health

# View API documentation
# Navigate to: http://localhost:8000/docs
```

## Architecture

### Service Pattern
The application follows a layered architecture with clear separation of concerns:

- **API Layer** (`main.py`): FastAPI endpoints with request/response validation
- **Models** (`models/`): Pydantic models for API contracts only (NOT for LLM responses)
- **Services** (`services/`): Business logic layer
  - `llm_service.py`: Core LLM interactions through Portkey with Langfuse tracking
  - `scoring_service.py`: Job scoring orchestration with concurrent processing

### Key Design Principles

1. **No Pydantic for LLM Outputs**: Output schemas are defined in LLM calls directly, not as separate Pydantic models. This avoids duplication with Langfuse prompt definitions.

2. **Prompt Management**: System prompts are stored in Langfuse and referenced by ID. Never hardcode prompts in the service.

3. **Concurrent Processing**: Job scoring uses asyncio with semaphore limiting (5 concurrent calls) to balance performance and rate limits.

4. **Error Resilience**: Individual job failures don't break the batch - errors are logged but processing continues.

### Integration Points

- **Langfuse**: Prompt storage, versioning, and observability
  - Prompts are fetched by ID (e.g., `job-vibe-scorer-v1`)
  - Traces capture full request/response cycle with metadata

- **Portkey**: LLM gateway with retry logic and caching
  - Handles model routing and fallbacks
  - Provides unified API across LLM providers

## Extension Pattern

When adding new endpoints:

1. Create request/response models in `models/`:
   ```python
   # models/request.py
   class NewFeatureRequest(BaseModel):
       # Only API contract fields
   
   # models/response.py  
   class NewFeatureResponse(BaseModel):
       # Only API response structure
   ```

2. Add service logic in `services/`:
   ```python
   # services/new_feature_service.py
   class NewFeatureService:
       def __init__(self):
           self.llm_service = LLMService()
       
       async def process(self, request):
           system_prompt = self.llm_service.get_system_prompt("prompt-id")
           # Implementation
   ```

3. Wire up endpoint in `main.py`:
   ```python
   @app.post("/new-feature")
   async def new_feature(request: NewFeatureRequest):
       # Handler implementation
   ```

4. Create prompt in Langfuse with unique ID and add to `config/setting.py`

## Configuration

Environment variables are managed through `.env` file (copy from `.env.sample`):

Required keys:
- `PORTKEY_API_KEY`: Portkey gateway authentication
- `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`: Langfuse integration
- `LANGFUSE_HOST`: Langfuse API endpoint (default: cloud instance)
- `OPENAI_API_KEY`: Required if using OpenAI through Portkey (set in environment or Portkey config)

Settings are loaded via Pydantic Settings in `config/setting.py` with sensible defaults.

### Portkey Setup
Portkey acts as a gateway and needs:
1. Valid Portkey API key
2. Provider configuration (currently set to OpenAI)
3. Provider's API key (e.g., OPENAI_API_KEY in environment)

## Testing

The `tests/` directory contains endpoint tests:
- `test_endpoint.py`: Tests the `/score-jobs` endpoint with sample data

Tests verify:
- Endpoint availability and response codes
- Response structure validation
- Score range validation (1.0 to 10.0 in 0.1 increments)
- Required fields in responses

## Important Implementation Details

- **Job ID Requirement**: Every job object must have an 'id' field for tracking through the scoring pipeline
- **Score Precision**: Vibe scores use 0.1 increments (1.0 to 10.0)
- **Trace IDs**: All LLM calls generate trace IDs for debugging in Langfuse dashboard
- **JSON Schema Validation**: LLM responses use structured output with JSON schema enforcement
- **System Prompt**: Uses Langfuse prompt ID `score_jobs` (configurable in settings)
  - Falls back to built-in prompt if Langfuse prompt not found
  - Label can be configured via `prompt_label` setting (default: "latest")
- **User Prompt Format**: Uses XML tags structure:
  ```xml
  <job_to_score>
  {job_json}
  </job_to_score>
  
  <scoring_prompt>
  {user_provided_criteria}
  </scoring_prompt>
  
  <positive_examples>
  {line_separated_examples}
  </positive_examples>
  
  <negative_examples>
  {line_separated_examples}
  </negative_examples>
  ```
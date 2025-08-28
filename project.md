## Project Context

This backend service is designed for running LLM calls with centralized prompt management and monitoring. The architecture prioritizes flexibility and avoiding duplication between prompt storage and code.

## Key Architectural Decisions

### Why No Pydantic for LLM Outputs
- **Single Source of Truth**: All prompts and output schemas are stored in Langfuse, not in code
- **Avoid Duplication**: Defining output structures in both Langfuse and code would create maintenance overhead
- **Flexibility**: Can modify prompts and output structures without code changes
- **Pydantic Usage**: Only used for API request/response contracts, not for LLM response validation

### Service Architecture
- **One-shot LLM calls**: Each endpoint makes simple, single LLM calls
- **Prompt Management**: System prompts pulled from Langfuse by ID
- **Monitoring**: Portkey handles routing/fallbacks, Langfuse handles observability

## Extension Pattern

This service will be extended with multiple endpoint types:
- Search query generation
- Cover letter generation  
- Various other generation and processing endpoints

Each new endpoint should follow the same pattern:
1. Create request/response models in `models/`
2. Add service logic in `services/`
3. Pull system prompts from Langfuse
4. Route through Portkey for execution

## Langfuse Setup

System prompts must be created in Langfuse with:
- Unique prompt IDs (referenced in settings)
- Output format definitions (if structured output needed)
- Version control handled in Langfuse UI

## Current Implementation Notes

- **Concurrency**: Job scoring runs in parallel with semaphore limiting (5 concurrent)
- **Error Handling**: Individual job failures don't break the batch
- **Job ID Requirement**: Each job must have an 'id' field for tracking
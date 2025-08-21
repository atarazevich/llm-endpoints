# Data Models & Validation

## 🎯 Core Requirements

### User's Output Requirements
- **"Rather complex structured output"** - Not simple text
- **Validated structure AND meaning** - Both shape and semantics
- **JSON response format** - Structured, parseable
- **Type safety with PydanticAI** - Chosen for strongest validation

## 🏗️ Model Design Decisions

### Request Models

#### SearchRequest
**Critical validations**:
- `search_prompt`: 1-2000 chars (prevent abuse)
- `model`: Optional enum (defaults to "default")
- Strip whitespace (prevent empty prompts)
- Min length 3 chars after stripping

**Why these limits?**
- 2000 chars: Portkey guardrail limit
- 3 chars minimum: Prevent useless queries
- Enum for models: Prevent arbitrary model injection

### Response Models

#### SearchResult (Complex Structure)
**User wanted "complex structured output"**:
```python
query_understanding: Dict[str, Any]  # Flexible nested structure
search_strategy: str                 # Semantic/exact/fuzzy
keywords: List[str]                  # Extracted terms
filters: Dict[str, Any]              # Dynamic filters
confidence_score: float              # 0.0-1.0 range
metadata: Dict[str, Any]             # Extensible
```

**Design rationale**:
- Dicts for flexibility (LLM outputs vary)
- Strict types where possible (confidence score)
- Descriptive field names for LLM understanding
- Pydantic descriptions guide LLM output

#### SearchResponse (Wrapper)
**Always includes**:
- `success`: Explicit success flag
- `data`: The actual result
- `model_used`: Audit trail
- `processing_time_ms`: Performance tracking
- `trace_id`: Debugging correlation

## ⚠️ Validation Strategies

### Input Validation (Pydantic)
```python
@validator('search_prompt')
def validate_prompt(cls, v):
    if len(v.strip()) < 3:
        raise ValueError("Prompt too short")
    return v.strip()
```
**Before** LLM Guard for efficiency

### Output Validation (PydanticAI)
- Automatic with `result_type=SearchResult`
- LLM forced to match schema
- Validation errors trigger retry
- Failed validation logged to Langfuse

### Semantic Validation
**Beyond structure**:
- Confidence score must be realistic
- Keywords must relate to prompt
- Strategy must match query type
- Filters must be valid for domain

## 📝 Model Evolution Patterns

### Adding Fields
**Safe additions** (backward compatible):
- Optional fields with defaults
- New keys in Dict fields
- Additional metadata

**Breaking changes** (version carefully):
- Required fields
- Type changes
- Renamed fields

### Versioning Strategy
Consider API versioning when:
- Removing fields
- Changing types
- Modifying validation rules

## 🚫 Anti-patterns Avoided

### DON'T:
- Use untyped dicts everywhere
- Skip validation for performance
- Allow unbounded lists
- Trust LLM output blindly
- Forget edge cases

### DO:
- Type as strictly as possible
- Validate at boundaries
- Set reasonable limits
- Provide clear descriptions
- Handle validation errors gracefully

## 📊 Performance Considerations

### Validation Overhead
- Pydantic validation: <1ms
- PydanticAI parsing: ~10ms
- Worth it for reliability

### Memory Usage
- SearchRequest: ~1KB
- SearchResult: ~5KB (depends on content)
- SearchResponse: ~6KB total

### Serialization
- Pydantic `.dict()`: Fast
- JSON serialization: Automatic
- No custom encoders needed

## 🔍 LLM Integration

### Schema as Prompt
PydanticAI converts schema to prompt:
```python
Field(..., description="Extracted keywords")
```
Becomes instruction for LLM

### Validation Feedback
Failed validations can guide retry:
1. LLM generates output
2. Pydantic validates
3. If invalid, error feeds back
4. LLM retries with error context

### Model Complexity Balance
Too simple: Doesn't capture needs
Too complex: LLM struggles to fill
**Sweet spot**: Our SearchResult structure

## 🔐 Security Through Models

### Input Sanitization
- Length limits prevent DOS
- Enum constraints prevent injection
- Validators strip dangerous content
- Type checking prevents confusion

### Output Safety
- Structured output prevents injection
- Validated types prevent errors
- Confidence scores enable filtering
- Metadata tracking for audit

## 📈 Monitoring via Models

### What to Track
- Invalid request frequency (possible attack)
- Validation failure rate (LLM issues)
- Processing time by model type
- Confidence score distribution

### Alert Triggers
- Validation failures > 10%
- Confidence always < 0.5
- Processing time > 5s
- Unusual model requests

## 🎯 Future Extensibility

### Planned Additions
```python
class SearchResult(BaseModel):
    # Existing fields...
    sources: Optional[List[str]] = None  # Future: Source attribution
    explanations: Optional[Dict] = None  # Future: Reasoning traces
    alternatives: Optional[List] = None  # Future: Multiple options
```

### Model Registry Pattern
Could add model versioning:
```python
MODEL_VERSIONS = {
    "v1": SearchResultV1,
    "v2": SearchResultV2,
}
```
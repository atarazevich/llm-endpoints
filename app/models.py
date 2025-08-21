from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from enum import Enum

class ModelChoice(str, Enum):
    GPT4 = "gpt-4"
    GPT35_TURBO = "gpt-3.5-turbo"
    CLAUDE_3 = "claude-3-sonnet"
    DEFAULT = "default"

class SearchRequest(BaseModel):
    search_prompt: str = Field(..., min_length=1, max_length=2000)
    model: Optional[ModelChoice] = ModelChoice.DEFAULT
    
    @validator('search_prompt')
    def validate_prompt(cls, v):
        # Basic validation before LLM Guard
        if len(v.strip()) < 3:
            raise ValueError("Prompt too short")
        return v.strip()

class SearchResult(BaseModel):
    """Complex structured output from LLM"""
    query_understanding: Dict[str, Any] = Field(
        ..., 
        description="Parsed understanding of the query"
    )
    search_strategy: str = Field(
        ..., 
        description="Recommended search strategy"
    )
    keywords: List[str] = Field(
        ..., 
        description="Extracted keywords"
    )
    filters: Dict[str, Any] = Field(
        default_factory=dict,
        description="Suggested filters"
    )
    confidence_score: float = Field(
        ..., 
        ge=0.0, 
        le=1.0,
        description="Confidence in interpretation"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional metadata"
    )

class SearchResponse(BaseModel):
    success: bool
    data: SearchResult
    model_used: str
    processing_time_ms: float
    trace_id: Optional[str] = None

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    trace_id: Optional[str] = None
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class SearchResult(BaseModel):
    """Complex structured output from LLM"""
    query_understanding: Dict[str, Any] = Field(
        ..., 
        description="Parsed understanding of the query including intent, domain, and specificity"
    )
    search_strategy: str = Field(
        ..., 
        description="Recommended search strategy (exact, fuzzy, semantic)"
    )
    keywords: List[str] = Field(
        ..., 
        description="Extracted keywords from the query",
        min_items=1
    )
    filters: Dict[str, Any] = Field(
        default_factory=dict,
        description="Suggested filters (date, type, category)"
    )
    confidence_score: float = Field(
        ..., 
        ge=0.0, 
        le=1.0,
        description="Confidence in interpretation (0-1)"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional metadata"
    )
    
    class Config:
        schema_extra = {
            "example": {
                "query_understanding": {
                    "intent": "research",
                    "domain": "technology",
                    "specificity": "high"
                },
                "search_strategy": "semantic",
                "keywords": ["quantum", "computing", "research"],
                "filters": {
                    "date_range": "last_year",
                    "document_type": "academic"
                },
                "confidence_score": 0.95,
                "metadata": {
                    "complexity": "high",
                    "suggested_sources": ["arxiv", "nature"]
                }
            }
        }

class SearchResponse(BaseModel):
    success: bool = Field(..., description="Whether the request was successful")
    data: SearchResult = Field(..., description="The structured search result")
    model_used: str = Field(..., description="The model that was used")
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")
    trace_id: Optional[str] = Field(None, description="Trace ID for debugging")
    
    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "data": SearchResult.Config.schema_extra["example"],
                "model_used": "gpt-4",
                "processing_time_ms": 1250.5,
                "trace_id": "550e8400-e29b-41d4-a716-446655440000"
            }
        }
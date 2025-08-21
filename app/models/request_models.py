from pydantic import BaseModel, Field, validator
from typing import Optional
from enum import Enum

class ModelChoice(str, Enum):
    GPT4 = "gpt-4"
    GPT35_TURBO = "gpt-3.5-turbo"
    CLAUDE_3 = "claude-3-sonnet"
    DEFAULT = "default"

class SearchRequest(BaseModel):
    search_prompt: str = Field(
        ..., 
        min_length=1, 
        max_length=2000,
        description="The search query to process"
    )
    model: Optional[ModelChoice] = Field(
        default=ModelChoice.DEFAULT,
        description="The model to use for processing"
    )
    
    @validator('search_prompt')
    def validate_prompt(cls, v):
        """Basic validation before LLM Guard"""
        if len(v.strip()) < 3:
            raise ValueError("Prompt too short")
        return v.strip()
    
    class Config:
        schema_extra = {
            "example": {
                "search_prompt": "Find the latest research on quantum computing",
                "model": "gpt-4"
            }
        }
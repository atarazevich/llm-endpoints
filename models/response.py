from pydantic import BaseModel, Field, validator
from typing import List, Optional

class JobScore(BaseModel):
    job_id: str
    vibe_score: float = Field(..., ge=1.0, le=10.0, description="Score from 1-10 with 0.1 steps")
    reasoning: str = Field(..., description="Explanation for the score")
    
    @validator('vibe_score')
    def validate_score_precision(cls, v):
        # Ensure it's in 0.1 steps
        if round(v * 10) != v * 10:
            raise ValueError("Score must be in 0.1 increments")
        return round(v, 1)  # Ensure clean float

class ScoringResponse(BaseModel):
    results: List[JobScore]
    total_jobs_processed: int
    prompt_version: Optional[str] = None
    trace_id: Optional[str] = None
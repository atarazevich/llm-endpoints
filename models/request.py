from pydantic import BaseModel, Field, validator
from typing import List, Dict, Any

class ScoringRequest(BaseModel):
    scoring_prompt: str = Field(..., description="Instructions for scoring criteria")
    jobs: List[Dict[str, Any]] = Field(..., description="List of job objects to score")
    positive_examples: List[str] = Field(default=[], description="Examples of good matches")
    negative_examples: List[str] = Field(default=[], description="Examples of poor matches")
    
    @validator('jobs')
    def validate_jobs_not_empty(cls, v):
        if not v:
            raise ValueError("Jobs list cannot be empty")
        return v
    
    @validator('jobs')
    def validate_job_has_id(cls, v):
        for job in v:
            if 'id' not in job:
                raise ValueError("Each job must have an 'id' field")
        return v
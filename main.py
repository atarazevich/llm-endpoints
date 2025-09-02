from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from models.request import ScoringRequest
from models.response import ScoringResponse
from services.scoring_service import ScoringService
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize services
scoring_service = ScoringService()

# Create FastAPI app
app = FastAPI(
    title="Job Scoring API",
    description="Score jobs based on vibe matching criteria",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/score-jobs", response_model=ScoringResponse)
async def score_jobs(request: ScoringRequest):
    """
    Score a batch of jobs based on provided criteria and examples.
    """
    try:
        logger.info(f"Scoring {len(request.jobs)} jobs")
        response = await scoring_service.score_jobs(request)
        logger.info(f"Successfully scored {response.total_jobs_processed} jobs")
        return response
        
    except Exception as e:
        logger.error(f"Error scoring jobs: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "llm-api"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
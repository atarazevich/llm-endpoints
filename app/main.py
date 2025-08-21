from fastapi import FastAPI, HTTPException, Depends, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv
import logging

from app.models import SearchRequest, SearchResponse, ErrorResponse
from app.services.llm_service import LLMService
from app.services.llm_guard import LLMGuardService
from app.middleware.security import (
    RateLimitMiddleware, 
    SecurityHeadersMiddleware,
    RequestLoggingMiddleware
)
from app.config.loader import ConfigLoader

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize services globally
llm_service = None
guard_service = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle"""
    global llm_service, guard_service
    
    # Startup
    logger.info("Starting up FastAPI application...")
    llm_service = LLMService()
    guard_service = LLMGuardService()
    
    yield
    
    # Shutdown
    logger.info("Shutting down FastAPI application...")
    if guard_service:
        await guard_service.client.aclose()

# Create FastAPI app
app = FastAPI(
    title="LLM API Service",
    version="1.0.0",
    description="Production-ready LLM API with prompt injection protection",
    lifespan=lifespan
)

# Add middleware
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RateLimitMiddleware, requests_per_minute=100)

# Security
security = HTTPBearer()

def verify_api_key(credentials: HTTPAuthorizationCredentials = Security(security)):
    """Verify API key from request against environment variable"""
    api_keys = ConfigLoader.get_allowed_api_keys()
    
    if not api_keys:
        logger.error("No API keys configured")
        raise HTTPException(status_code=500, detail="Service misconfigured")
    
    if credentials.credentials not in api_keys:
        logger.warning(f"Invalid API key attempt: {credentials.credentials[:8]}...")
        raise HTTPException(status_code=403, detail="Invalid API key")
    
    return credentials.credentials

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "llm-api"}

@app.post("/api/v1/search", response_model=SearchResponse)
async def search_endpoint(
    request: SearchRequest,
    api_key: str = Depends(verify_api_key)
):
    """
    Main search endpoint with:
    - API key authentication
    - Prompt injection detection
    - Structured output validation
    - Model routing through Portkey
    - Monitoring via Langfuse
    """
    try:
        logger.info(f"Processing search request from API key: {api_key[:8]}...")
        
        # Step 1: Validate for prompt injection
        injection_check = await guard_service.check_prompt_injection(
            request.search_prompt
        )
        
        if injection_check["is_injection"]:
            logger.warning(f"Prompt injection detected: {injection_check['reason']}")
            raise HTTPException(
                status_code=400, 
                detail=f"Prompt injection detected: {injection_check['reason']}"
            )
        
        # Step 2: Process through LLM with Portkey + Langfuse
        result = await llm_service.process_search(
            prompt=request.search_prompt,
            model=request.model,
            user_id=api_key  # Track by API key for analytics
        )
        
        logger.info(f"Successfully processed search request, trace_id: {result.trace_id}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        # Log to Langfuse for debugging
        await llm_service.log_error(str(e), request.dict())
        raise HTTPException(status_code=500, detail="Internal processing error")

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=exc.detail,
            detail=str(exc)
        ).dict()
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """General exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error",
            detail="An unexpected error occurred"
        ).dict()
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
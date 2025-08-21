from typing import Optional, Dict, Any
from app.models import SearchResult, SearchResponse, ModelChoice
from app.services.llm_orchestrator import LLMOrchestrator
from app.services.trace_manager import TraceManager
from app.config.loader import ConfigLoader
import logging

logger = logging.getLogger(__name__)

class LLMService:
    """High-level service for LLM operations"""
    
    def __init__(self):
        config = ConfigLoader.load_portkey_config()
        self.orchestrator = LLMOrchestrator(config)
        self.trace_manager = TraceManager()
    
    async def process_search(
        self, 
        prompt: str, 
        model: Optional[ModelChoice] = None,
        user_id: Optional[str] = None
    ) -> SearchResponse:
        """
        High-level orchestration of search processing.
        Delegates actual work to specialized components.
        """
        # Start tracing
        trace = await self.trace_manager.start_trace(
            operation="search_processing",
            user_id=user_id,
            metadata={"model": model.value if model else "default"}
        )
        
        try:
            # Orchestrate the LLM call
            result = await self.orchestrator.execute(
                prompt=prompt,
                model=model,
                trace_id=trace.id
            )
            
            # Mark trace as successful
            await self.trace_manager.complete_trace(trace.id, success=True)
            
            return self._build_response(result, trace.id)
            
        except Exception as e:
            # Handle failure
            await self.trace_manager.fail_trace(trace.id, error=str(e))
            logger.error(f"Search processing failed: {e}")
            raise
    
    def _build_response(self, result: Dict[str, Any], trace_id: str) -> SearchResponse:
        """Build the response object"""
        return SearchResponse(
            success=True,
            data=result['data'],
            model_used=result['model_used'],
            processing_time_ms=result['processing_time_ms'],
            trace_id=trace_id
        )
    
    async def log_error(self, error: str, context: dict):
        """Delegate error logging to trace manager"""
        await self.trace_manager.log_error(error, context)
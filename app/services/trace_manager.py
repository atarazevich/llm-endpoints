from typing import Optional, Dict, Any
from dataclasses import dataclass
from datetime import datetime
import uuid
import os
from langfuse import Langfuse
from langfuse.decorators import langfuse_context
import logging

logger = logging.getLogger(__name__)

@dataclass
class Trace:
    id: str
    operation: str
    user_id: Optional[str]
    started_at: datetime
    metadata: Dict[str, Any]

class TraceManager:
    """Manages tracing and observability"""
    
    def __init__(self):
        self.langfuse = Langfuse(
            public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
            secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
            host=os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
        )
        self.active_traces = {}
    
    async def start_trace(
        self,
        operation: str,
        user_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Trace:
        """Start a new trace"""
        trace_id = str(uuid.uuid4())
        
        trace = Trace(
            id=trace_id,
            operation=operation,
            user_id=user_id,
            started_at=datetime.utcnow(),
            metadata=metadata or {}
        )
        
        self.active_traces[trace_id] = trace
        
        # Initialize Langfuse trace
        self.langfuse.trace(
            id=trace_id,
            name=operation,
            user_id=user_id,
            metadata=metadata
        )
        
        logger.info(f"Started trace {trace_id} for operation {operation}")
        return trace
    
    async def complete_trace(self, trace_id: str, success: bool = True):
        """Mark trace as completed"""
        if trace_id in self.active_traces:
            trace = self.active_traces[trace_id]
            
            # Update Langfuse
            self.langfuse.trace(
                id=trace_id,
                output={"success": success},
                level="INFO" if success else "ERROR"
            )
            
            logger.info(f"Completed trace {trace_id} with success={success}")
            del self.active_traces[trace_id]
    
    async def fail_trace(self, trace_id: str, error: str):
        """Mark trace as failed"""
        if trace_id in self.active_traces:
            self.langfuse.trace(
                id=trace_id,
                output={"success": False, "error": error},
                level="ERROR"
            )
            
            logger.error(f"Failed trace {trace_id}: {error}")
            del self.active_traces[trace_id]
    
    async def log_error(self, error: str, context: Dict[str, Any]):
        """Log an error outside of trace context"""
        trace_id = str(uuid.uuid4())
        self.langfuse.trace(
            id=trace_id,
            name="error",
            metadata={"error": error, "context": context},
            level="ERROR"
        )
        logger.error(f"Logged error: {error}, context: {context}")
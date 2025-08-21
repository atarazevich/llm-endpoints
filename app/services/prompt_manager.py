from typing import Dict, Any, Optional
from langfuse import Langfuse
import os
from cachetools import TTLCache
import logging

logger = logging.getLogger(__name__)

class PromptManager:
    """Manages prompt retrieval and caching from Langfuse"""
    
    def __init__(self):
        self.client = Langfuse(
            public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
            secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
            host=os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
        )
        # Cache prompts for 5 minutes
        self.cache = TTLCache(maxsize=100, ttl=300)
    
    async def get_production_prompt(self, name: str) -> str:
        """Get production version of a prompt"""
        return await self.get_prompt(name, "production")
    
    async def get_prompt(
        self, 
        name: str, 
        version: str = "production"
    ) -> str:
        """Get prompt from Langfuse with caching"""
        cache_key = self._get_cache_key(name, version)
        
        # Check cache
        if cache_key in self.cache:
            logger.debug(f"Using cached prompt: {cache_key}")
            return self.cache[cache_key]
        
        # Fetch from Langfuse
        prompt = await self._fetch_prompt(name, version)
        
        # Cache it
        self.cache[cache_key] = prompt
        return prompt
    
    async def _fetch_prompt(self, name: str, version: str) -> str:
        """Fetch prompt from Langfuse"""
        try:
            prompt_obj = self.client.get_prompt(
                name=name,
                version=version
            )
            logger.info(f"Fetched prompt from Langfuse: {name}:{version}")
            return prompt_obj.prompt
        except Exception as e:
            logger.warning(f"Failed to fetch prompt from Langfuse: {e}")
            # Fallback to default if Langfuse is unavailable
            return self._get_fallback_prompt(name)
    
    def _get_cache_key(self, name: str, version: str) -> str:
        """Generate cache key"""
        return f"{name}:{version}"
    
    def _get_fallback_prompt(self, name: str) -> str:
        """Fallback prompts if Langfuse is unavailable"""
        fallbacks = {
            "search_analyzer": """You are a search query analyzer. 
            Parse the user's search intent and return structured data.
            
            Extract:
            1. Query understanding (intent, domain, specificity)
            2. Search strategy (exact, fuzzy, semantic)
            3. Keywords (important terms)
            4. Filters (date, type, category)
            5. Confidence score (0-1)
            
            Be precise and structured in your response."""
        }
        return fallbacks.get(name, "You are a helpful assistant.")
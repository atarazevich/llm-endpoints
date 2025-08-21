import httpx
from typing import Dict, Any
import os
import logging

logger = logging.getLogger(__name__)

class LLMGuardService:
    """Integration with your deployed LLM Guard instance"""
    
    def __init__(self):
        self.base_url = os.getenv("LLM_GUARD_URL", "http://localhost:8000")
        self.client = httpx.AsyncClient(timeout=5.0)
        self.enabled = bool(os.getenv("LLM_GUARD_URL"))
    
    async def check_prompt_injection(self, prompt: str) -> Dict[str, Any]:
        """Check prompt for injection attempts"""
        if not self.enabled:
            logger.info("LLM Guard is disabled, skipping check")
            return {"is_injection": False, "reason": None}
        
        try:
            response = await self.client.post(
                f"{self.base_url}/analyze/prompt",
                json={
                    "prompt": prompt,
                    "scanners": [
                        "PromptInjection",
                        "BannedTopics", 
                        "Toxicity",
                        "Secrets",
                        "Code"
                    ]
                }
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Check if any scanner detected issues
                is_safe = result.get("is_safe", True)
                issues = result.get("scanners_results", {})
                
                if not is_safe:
                    # Find which scanner triggered
                    for scanner, details in issues.items():
                        if not details.get("is_safe", True):
                            logger.warning(f"Prompt injection detected by {scanner}: {prompt[:50]}...")
                            return {
                                "is_injection": True,
                                "reason": f"{scanner}: {details.get('reason', 'Detected')}"
                            }
                
                logger.debug("Prompt passed LLM Guard checks")
                return {"is_injection": False, "reason": None}
            
            # If LLM Guard returns non-200, log but don't block
            logger.warning(f"LLM Guard returned {response.status_code}")
            return {"is_injection": False, "reason": None}
            
        except httpx.TimeoutException:
            logger.warning("LLM Guard timeout - proceeding without check")
            return {"is_injection": False, "reason": None}
        except Exception as e:
            # Log error but don't block requests if guard is down
            logger.error(f"LLM Guard error: {e}")
            return {"is_injection": False, "reason": None}
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()
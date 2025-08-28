from langfuse import Langfuse
from portkey_ai import Portkey
from typing import Dict, Any, Optional
import json
from config.settings import settings

class LLMService:
    def __init__(self):
        # Initialize Langfuse
        self.langfuse = Langfuse(
            public_key=settings.langfuse_public_key,
            secret_key=settings.langfuse_secret_key,
            host=settings.langfuse_host
        )
        
        # Initialize Portkey
        self.portkey = Portkey(
            api_key=settings.portkey_api_key,
            config={
                "retry": {"attempts": settings.max_retries},
                "cache": {"mode": "simple"}
            }
        )
    
    def get_system_prompt(self, prompt_id: str) -> str:
        """Fetch system prompt from Langfuse"""
        prompt = self.langfuse.get_prompt(prompt_id)
        return prompt.compile()
    
    async def call_llm(
        self,
        system_prompt: str,
        user_prompt: str,
        trace_name: str = "scoring",
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Make LLM call through Portkey with Langfuse tracking"""
        
        # Start Langfuse trace
        trace = self.langfuse.trace(
            name=trace_name,
            metadata=metadata or {}
        )
        
        generation = trace.generation(
            name="score_job",
            model=settings.default_model,
            input={
                "system": system_prompt,
                "user": user_prompt
            }
        )
        
        try:
            # Make the call through Portkey
            response = await self.portkey.chat.completions.create(
                model=settings.default_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=settings.temperature,
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "job_score",
                        "schema": {
                            "type": "object",
                            "properties": {
                                "vibe_score": {
                                    "type": "number",
                                    "minimum": 1,
                                    "maximum": 10,
                                    "multipleOf": 0.1
                                },
                                "reasoning": {
                                    "type": "string"
                                }
                            },
                            "required": ["vibe_score", "reasoning"]
                        }
                    }
                }
            )
            
            result = json.loads(response.choices[0].message.content)
            
            # Update generation with output
            generation.update(
                output=result,
                usage={
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens
                }
            )
            
            return result
            
        except Exception as e:
            generation.update(
                output={"error": str(e)},
                level="ERROR"
            )
            raise
        finally:
            generation.end()
            trace.update(output={"trace_id": trace.id})
            
        return {"trace_id": trace.id}
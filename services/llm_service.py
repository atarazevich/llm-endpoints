from langfuse import Langfuse
from portkey_ai import AsyncPortkey
from typing import Dict, Any, Optional
import json
from config.setting import settings

class LLMService:
    def __init__(self):
        # Initialize Langfuse
        self.langfuse = Langfuse(
            public_key=settings.langfuse_public_key,
            secret_key=settings.langfuse_secret_key,
            host=settings.langfuse_host
        )
        
        # Initialize Portkey with async support
        # Use virtual key if available, otherwise use provider + auth header
        if settings.portkey_virtual_key:
            # Using virtual key (API key stored in Portkey vault)
            self.portkey = AsyncPortkey(
                api_key=settings.portkey_api_key,
                virtual_key=settings.portkey_virtual_key
            )
        elif settings.openai_api_key:
            # Using direct OpenAI API key
            self.portkey = AsyncPortkey(
                api_key=settings.portkey_api_key,
                provider="openai",
                Authorization=f"Bearer {settings.openai_api_key}"
            )
        else:
            # Fallback - use provider without auth (will need OPENAI_API_KEY in env)
            self.portkey = AsyncPortkey(
                api_key=settings.portkey_api_key,
                provider="openai"
            )
    
    def get_system_prompt(self, prompt_id: str, label: str = None) -> str:
        """Fetch system prompt from Langfuse
        
        Args:
            prompt_id: The ID of the prompt in Langfuse
            label: Optional label (e.g., 'production', 'latest'). If None, fetches latest version.
        """
        try:
            if label:
                prompt = self.langfuse.get_prompt(prompt_id, label=label)
            else:
                # Fetch the latest version without label requirement
                prompt = self.langfuse.get_prompt(prompt_id, label="latest")
            return prompt.compile()
        except Exception as e:
            # Log the error and provide a fallback
            print(f"Warning: Could not fetch prompt '{prompt_id}' from Langfuse: {e}")
            print("Using fallback system prompt for scoring")
            
            # Fallback system prompt for testing
            fallback_prompt = """You are a job scoring assistant. Your task is to evaluate job postings based on the provided criteria and examples.

Analyze the job details, scoring prompt, and positive/negative examples to determine how well the job matches the desired criteria.

Provide a vibe_score from 1.0 to 10.0 (in 0.1 increments) where:
- 1.0-3.0: Poor match
- 3.1-5.0: Below average match  
- 5.1-7.0: Average to good match
- 7.1-9.0: Very good match
- 9.1-10.0: Excellent match

Also provide clear reasoning explaining your score based on how the job aligns with the criteria and examples provided."""
            
            return fallback_prompt
    
    async def call_llm(
        self,
        system_prompt: str,
        user_prompt: str,
        trace_name: str = "scoring",
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Make LLM call through Portkey"""
        
        import uuid
        trace_id = str(uuid.uuid4())
        
        try:
            # Configure the client with trace ID and metadata
            client = self.portkey
            if metadata or trace_id:
                client = self.portkey.with_options(
                    trace_id=trace_id,
                    metadata=metadata or {}
                )
            
            # Make the call through Portkey
            response = await client.chat.completions.create(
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
            
            # Log the successful call
            print(f"LLM call successful for {trace_name}: score={result.get('vibe_score')}")
            
            return result
            
        except Exception as e:
            print(f"Error in LLM call: {e}")
            raise
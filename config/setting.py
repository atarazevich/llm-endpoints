from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # API Keys (from env vars)
    portkey_api_key: str
    portkey_virtual_key: Optional[str] = None  # Virtual key for Portkey (if using vault)
    openai_api_key: Optional[str] = None  # OpenAI API key (if not using virtual key)
    langfuse_public_key: str
    langfuse_secret_key: str
    langfuse_host: str = "https://cloud.langfuse.com"
    
    # LLM Config
    default_model: str = "gpt-4o-mini"  # Supports structured outputs and is cost-effective
    max_retries: int = 3
    temperature: float = 0.2
    
    # Concurrency Config
    max_concurrent_llm_calls: int = 100  # Semaphore limit for concurrent LLM calls
    
    # Prompt IDs
    scoring_system_prompt_id: str = "score_jobs"
    prompt_label: Optional[str] = "latest"  # Use 'production', 'latest', or None
    
    class Config:
        env_file = ".env"
        extra = "ignore"  # Ignore extra environment variables

settings = Settings()
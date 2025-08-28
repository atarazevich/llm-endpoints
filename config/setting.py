from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # API Keys (from env vars)
    portkey_api_key: str
    langfuse_public_key: str
    langfuse_secret_key: str
    langfuse_host: str = "https://cloud.langfuse.com"
    
    # LLM Config
    default_model: str = "gpt-4-turbo"
    max_retries: int = 3
    temperature: float = 0.2
    
    # Prompt IDs
    scoring_system_prompt_id: str = "job-vibe-scorer-v1"
    
    class Config:
        env_file = ".env"

settings = Settings()
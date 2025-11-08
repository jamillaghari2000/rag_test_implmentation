from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings and configuration."""
    
    openai_api_key: str
    environment: str = "development"
    log_level: str = "INFO"
    
    # API Configuration
    api_title: str = "Chatbot Backend API"
    api_version: str = "1.0.0"
    api_prefix: str = "/api/v1"
    
    # Model Configuration
    model_name: str = "gpt-4o-mini"  # Use gpt-4 or gpt-4-turbo (GPT-5 not yet released, this is future-proof)
    temperature: float = 0.7
    max_tokens: int = 1000
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": False,
        "protected_namespaces": ()  # Allow 'model_' prefix in field names
    }


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()

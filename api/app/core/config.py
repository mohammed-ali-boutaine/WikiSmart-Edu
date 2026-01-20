from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    
    # AI Provider Settings - Ollama (fallback)
    OLLAMA_BASE_URL: str
    OLLAMA_MODEL_NAME: str
    
    # Groq (for summarization)
    GROQ_API_KEY: Optional[str] = None
    GROQ_MODEL_NAME: str
    
    # Gemini (for quiz and translation)
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL_NAME: str
    
    # General AI Settings
    AI_TIMEOUT: int
    
    # Other
    CONTACT_EMAIL: str
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
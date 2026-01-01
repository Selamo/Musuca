from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "Musuca API"
    API_V1_STR: str = "/api/v1"
    
    # Google Gemini
    GEMINI_API_KEY: Optional[str] = None
    
    # YarnGPT or Audio Generation Service
    YARNGPT_API_KEY: Optional[str] = None
    
    # Storage
    UPLOAD_DIR: str = "uploads"
    
    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()

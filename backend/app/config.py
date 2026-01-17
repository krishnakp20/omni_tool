from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
import json
import os


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = ""
    DB_NAME: str = "lead_management"
    
    # JWT
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    USE_REDIS: bool = False
    
    # Encryption
    ENCRYPTION_KEY: str
    
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore",  # Ignore extra env vars that don't match fields
    )
    
    @property
    def CORS_ORIGINS(self) -> List[str]:
        """Parse CORS_ORIGINS from environment and return as list"""
        # Get from environment directly to avoid pydantic parsing issues
        v = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173")
        
        # If None or empty string, return default
        if not v or not v.strip():
            return ["http://localhost:3000", "http://localhost:5173"]
        
        # Try to parse as JSON first
        try:
            parsed = json.loads(v)
            if isinstance(parsed, list):
                return parsed
        except (json.JSONDecodeError, ValueError):
            pass
        
        # Treat as comma-separated string
        origins = [origin.strip() for origin in v.split(',') if origin.strip()]
        return origins if origins else ["http://localhost:3000", "http://localhost:5173"]


settings = Settings()


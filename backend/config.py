from pydantic_settings import BaseSettings
from typing import Optional, List


class Settings(BaseSettings):
    # App settings
    APP_NAME: str = "Emotion API"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = "sqlite:///./emotion.db"

    # JWT
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS
    ALLOWED_ORIGINS: Optional[str] = None  # Comma-separated list from env

    @property
    def allowed_origins(self) -> List[str]:
        """Parse ALLOWED_ORIGINS into a list, or return empty list if not set."""
        if self.ALLOWED_ORIGINS:
            return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]
        return []

    class Config:
        env_file = ".env"


settings = Settings()

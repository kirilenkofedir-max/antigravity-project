from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Settings(BaseSettings):
    # Telegram
    TELEGRAM_BOT_TOKEN: SecretStr
    # AI
    GOOGLE_API_KEY: SecretStr
    
    # Knowledge Base
    KNOWLEDGE_FILE_PATH: str = "src/data/tarot_meanings.txt"
    
    # Database
    PG_CONNECTION_STRING: str = "postgresql+asyncpg://tarot:tarot123@localhost:5432/tarot_bot"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Rate Limiting & Optimization
    LLM_CALLS_PER_MINUTE: int = 5
    DEBOUNCE_TIME: float = 5.0
    
    # Mini App
    WEBAPP_URL: str = "https://127.0.0.1:8000/webapp"
    
    # Feature Flags
    USE_POSTGRES: bool = False
    USE_RATE_LIMITING: bool = False
    USE_MESSAGE_AGGREGATION: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,
        extra="ignore",
        case_sensitive=False
    )

settings = Settings()

import structlog
logger = structlog.get_logger()
logger.info("config_loaded", webapp_url=settings.WEBAPP_URL)

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "alertmanager-ai-feishu"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    LOG_MAX_SIZE_MB: int = 10
    LOG_BACKUP_COUNT: int = 5

    AI_BASE_URL: str = "https://api.deepseek.com"
    AI_API_KEY: str = ""
    AI_MODEL: str = "deepseek-v4-pro"
    AI_TIMEOUT_SECONDS: float = 120.0

    FEISHU_WEBHOOK_URL: str = ""
    HTTP_TIMEOUT_SECONDS: float = 15.0

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()

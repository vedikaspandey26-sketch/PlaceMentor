from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from pathlib import Path

# .env lives at the repository root (one level above backend/)
ROOT_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    app_env: str = "development"
    secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 10080

    database_url: str = "sqlite:///./placementor.db"
    chroma_persist_dir: str = "./chroma_data"
    chroma_collection: str = "placementor_companies"

    gemini_api_key: str = ""
    gemini_model: str = "gemini-1.5-pro"

    youtube_api_key: str = ""
    google_calendar_client_id: str = ""
    google_calendar_client_secret: str = ""
    gmail_client_id: str = ""
    gmail_client_secret: str = ""

    next_public_api_url: str = "http://localhost:8000"

    model_config = SettingsConfigDict(
        env_file=str(ROOT_ENV_FILE) if ROOT_ENV_FILE.exists() else ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()

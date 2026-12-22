from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# Project root:
# ai-revenue-agent/
BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "AI Revenue Agent"
    app_version: str = "0.1.0"
    debug: bool = True

    # Database
    database_url: str

    # AI provider
    ai_provider: str = "groq"

    # Groq
    groq_api_key: str = ""
    groq_model: str = ""

    # OpenAI
    openai_api_key: str = ""
    openai_model: str = ""

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
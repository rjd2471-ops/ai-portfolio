
# Validate application environment variables.
from pydantic_settings import BaseSettings, SettingsConfigDict

# Cache settings so they are not loaded repeatedly.
from functools import lru_cache


class Settings(BaseSettings):

    # Configuration for reading the .env file.
    model_config = SettingsConfigDict(
        env_file="C:/Users/PC/Desktop/my-portfolio/.env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # Application configuration.
    APP_NAME: str = "Rajveer Portfolio"
    APP_ENV: str = "development"

    # Database configuration.
    DATABASE_URL: str

    # Gemini API configuration.
    GEMINI_API_KEY: str
    GEMINI_MODEL: str
    GEMINI_EMBEDDING_MODEL: str = "gemini-embedding-001"

    #for private space.
    SECRET_KEY: str
    ADMIN_EMAIL: str
    SUPABASE_URL : str


@lru_cache
def get_settings():

    # Create and return the cached settings object.
    return Settings()

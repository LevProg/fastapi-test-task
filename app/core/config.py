from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Organizations Directory API"
    api_key: str = "dev-static-api-key"
    database_url: str = "sqlite+aiosqlite:///./app.db"
    api_prefix: str = "/api/v1"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()

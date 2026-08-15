from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_")

    database_url: str = (
        "postgresql+psycopg2://testuser:testpass@localhost:55432/tender_status_tracker"
    )
    redis_url: str = "redis://localhost:6379/0"
    tenders_list_cache_ttl_seconds: int = 10


settings = Settings()

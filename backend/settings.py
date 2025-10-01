from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    ENV: str = "dev"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    STORAGE_DIR: str = "/data/artifacts"
    DATABASE_URL: str = "sqlite:///./auto_lister.db"

    STRIPE_SECRET_KEY: str | None = None
    STRIPE_PRICE_CREDITS_10: str | None = None
    FRONTEND_ORIGIN: str = "http://localhost:3000"
    CORS: str = "http://localhost:3000"

    R2_ACCOUNT_ID: str | None = None
    R2_ACCESS_KEY_ID: str | None = None
    R2_SECRET_ACCESS_KEY: str | None = None
    R2_BUCKET: str | None = None
    R2_PUBLIC_BASE: str | None = None

    class Config:
        env_file = ".env"

@lru_cache
def get_settings() -> Settings:
    return Settings()

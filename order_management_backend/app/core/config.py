from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    model_config = SettingsConfigDict(env_file=".env")

    APP_NAME: str = "Order Management Backend"
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/database"
    JWT_SECRET_KEY: str = "change-me-when-you-deploy-to-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60  # 1 hour

settings = Settings()

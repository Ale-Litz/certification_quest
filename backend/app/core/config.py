"""Configuração central da aplicação (variáveis de ambiente)."""
from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Study Platform API"
    environment: str = "development"
    database_url: str = "sqlite:///./study_platform.db"
    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 60 * 24

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()

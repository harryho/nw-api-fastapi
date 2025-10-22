from functools import lru_cache
from typing import List

from pydantic import AnyHttpUrl, Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    project_name: str = Field(default="Northwind API")
    environment: str = Field(default="local")
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:YourStrong%40Passw0rd@localhost:5432/northwind"
    )
    jwt_secret_key: str = Field(default="change-me")
    jwt_algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=30)
    log_level: str = Field(default="INFO")
    cors_allow_origins: List[AnyHttpUrl] | List[str] = Field(default_factory=lambda: ["*"])
    metrics_enabled: bool = Field(default=True)
    aws_region: str = Field(default="us-east-1")
    ecr_repository: str = Field(default="nw-api")
    cdk_stack_name: str = Field(default="NorthwindApiStack")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

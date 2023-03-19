from pydantic import BaseSettings


class Settings(BaseSettings):
    DB_URL: str = "sqlite:///registry.db"
    APP_NAME: str = "Topic Registry"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

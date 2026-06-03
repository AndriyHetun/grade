from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://kadry_user:kadry_pass@postgres:5432/kadry_db"
    SECRET_KEY: str = "kadry_secret_key_for_jwt_auth_viit_2024"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    PASSWORD_MAX_AGE_DAYS: int = 30
    UPLOAD_DIR: str = "/uploads"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()

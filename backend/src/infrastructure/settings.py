# infrastructure/settings.py — Configuración 12-factor vía pydantic-settings (vector 3 §2.4)
# Sin secretos en el código. Los valores reales vienen de .env (no commiteado).
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Base de datos
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/reservas_dev"

    # JWT / Auth (D-A)
    jwt_secret_key: str = "CHANGE_ME_IN_DOT_ENV"  # noqa: S105 — placeholder de dev, real en .env
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60

    # OTP (magic-link — DEC-01 cerrado)
    otp_expire_minutes: int = 15

    # App
    app_env: str = "development"
    allowed_origins: list[str] = ["http://localhost:3000"]


settings = Settings()

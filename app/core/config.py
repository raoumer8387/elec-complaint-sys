from functools import lru_cache
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "Electricity Management & Complaint System"
    app_env: str = "development"
    debug: bool = False
    log_level: str = "INFO"
    api_v1_prefix: str = "/api/v1"

    # Database
    database_url: str = "postgresql+asyncpg://elec_user:elec_pass@localhost:5432/elec_db"
    db_pool_size: int = 10
    db_max_overflow: int = 20

    # JWT & Auth
    jwt_secret_key: str = "change-this-super-secret-key-in-production-min-32-chars"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    password_reset_token_expire_minutes: int = 30
    cookie_secure: bool = True
    cookie_samesite: Literal["lax", "strict", "none"] = "strict"
    refresh_cookie_name: str = "refresh_token"

    # Rate Limiting
    rate_limit_enabled: bool = True
    login_rate_limit_max: int = 10
    login_rate_limit_window_seconds: int = 300
    forgot_password_rate_limit_max: int = 5
    forgot_password_rate_limit_window_seconds: int = 300

    # CORS
    cors_origins: str = "http://localhost:3000,http://localhost:5173"

    # Storage
    storage_backend: str = "local"
    local_storage_dir: str = "./uploads"
    storage_base_url: str = "/uploads"
    max_upload_size_bytes: int = 10 * 1024 * 1024  # 10 MB

    # Email
    email_backend: str = "console"
    email_from: str = "noreply@elec-system.local"
    frontend_base_url: str = "http://localhost:3000"

    # Web Push (VAPID)
    vapid_public_key: str = ""
    vapid_private_key: str = ""
    vapid_claims_email: str = "mailto:admin@elec-system.local"

    # Background Jobs
    overdue_job_interval_seconds: int = 3600

    # Seed Default Admin
    seed_admin_email: str = "admin@elec-system.local"
    seed_admin_password: str = "AdminPassword123!"
    seed_admin_name: str = "System Administrator"
    seed_admin_phone: str = "+1-555-000-0001"

    @field_validator("cookie_samesite", mode="before")
    @classmethod
    def normalize_samesite(cls, v: str) -> str:
        return v.lower() if isinstance(v, str) else v

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()

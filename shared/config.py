from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[1]
PREFIX = '/Joseph-Ghanem'


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT / '.env', extra='ignore', hide_input_in_errors=True
    )
    database_url: str
    jwt_secret: str = Field(min_length=32)
    service_secret: str = Field(min_length=32)
    jwt_issuer: str = 'joseph-security-platform'
    jwt_audience: str = 'security-services'
    auth_rate_limit: int = Field(default=30, ge=1, le=1000)
    auth_rate_window_seconds: int = Field(default=60, ge=1, le=3600)
    token_minutes: int = Field(default=30, ge=1, le=1440)
    users_url: str = 'http://127.0.0.1:8001'
    assets_url: str = 'http://127.0.0.1:8002'
    incidents_url: str = 'http://127.0.0.1:8003'
    audit_url: str = ''
    notification_url: str = ''
    integration_timeout: float = Field(default=3.0, gt=0, le=30)

    @field_validator('jwt_secret', 'service_secret')
    @classmethod
    def reject_example_keys(cls, value: str) -> str:
        if value.startswith('replace_with_'):
            raise ValueError('Replace the example key with a generated secret')
        return value


@lru_cache
def settings():
    secrets_dir = Path('/run/secrets')
    return Settings(_secrets_dir=secrets_dir if secrets_dir.is_dir() else None)

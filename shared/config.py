from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[1]
PREFIX = '/Joseph-Ghanem'


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / '.env', extra='ignore')
    database_url: str
    jwt_secret: str = Field(min_length=32)
    service_secret: str = Field(min_length=32)
    jwt_issuer: str = 'joseph-security-platform'
    jwt_audience: str = 'security-services'
    token_minutes: int = Field(default=30, ge=1, le=1440)
    users_url: str = 'http://127.0.0.1:8001'
    assets_url: str = 'http://127.0.0.1:8002'
    incidents_url: str = 'http://127.0.0.1:8003'
    audit_url: str = ''
    notification_url: str = ''
    integration_timeout: float = Field(default=3.0, gt=0, le=30)


@lru_cache
def settings():
    return Settings()

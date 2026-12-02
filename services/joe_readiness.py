"""Dependency-aware readiness for services with synchronous upstream calls."""
import httpx
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from services.joe_common import PREFIX
from shared.config import PREFIX as TEAM_PREFIX, settings
from shared.db import SessionLocal


def add_readiness(app, *dependencies):
    @app.get(PREFIX + '/ready', tags=['Operations'],
             responses={503: {'description': 'A required dependency is unavailable'}})
    def ready():
        checks = {}
        try:
            with SessionLocal() as db:
                db.execute(text('SELECT 1'))
            checks['database'] = 'ready'
        except SQLAlchemyError:
            checks['database'] = 'unavailable'

        cfg = settings()
        with httpx.Client(timeout=cfg.integration_timeout) as client:
            for name in dependencies:
                try:
                    response = client.get(getattr(cfg, name + '_url') + TEAM_PREFIX + '/health')
                    available = response.is_success and response.json().get('status') == 'ok'
                except (httpx.HTTPError, ValueError, AttributeError):
                    available = False
                checks[name] = 'ready' if available else 'unavailable'
        available = all(value == 'ready' for value in checks.values())
        return JSONResponse(status_code=200 if available else 503,
                            content={'status': 'ready' if available else 'unavailable', 'checks': checks})

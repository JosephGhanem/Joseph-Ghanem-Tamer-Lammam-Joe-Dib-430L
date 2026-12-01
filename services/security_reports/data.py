"""Read authorized, paginated service APIs; never substitute invented data."""
from contextlib import contextmanager
from functools import lru_cache
from threading import Lock

import httpx
from fastapi import HTTPException
from pydantic import Field, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

from services.security_reports.resilience import Circuit, ReportCache
from services.threat_intelligence.analytics import SeverityTrend
from shared.config import ROOT, settings

_instances = Lock()


class ReportSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / '.env', extra='ignore')
    threats_url: str = 'http://127.0.0.1:8004'
    logs_url: str = 'http://127.0.0.1:8005'
    vulnerabilities_url: str = 'http://127.0.0.1:8007'
    vulnerabilities_path: str = '/Joe-Dib/vulnerabilities'
    report_breaker_failures: int = Field(default=3, ge=1)
    report_breaker_cooldown: int = Field(default=10, ge=1)
    report_cache_ttl: int = Field(default=30, ge=0)


@lru_cache
def report_settings():
    return ReportSettings()


@lru_cache(maxsize=32)
def _circuit(endpoint, failures, cooldown):
    return Circuit(failures, cooldown)


@lru_cache(maxsize=8)
def _report_cache(ttl):
    return ReportCache(ttl)


def circuit(endpoint, failures, cooldown):
    with _instances:
        return _circuit(endpoint, failures, cooldown)


def report_cache(ttl):
    with _instances:
        return _report_cache(ttl)


@contextmanager
def upstream(base, path, source, token):
    if not base.startswith(('http://', 'https://')) or not path.startswith('/') or path.startswith('//'):
        raise HTTPException(503, f'{source.capitalize()} report source configuration is invalid')
    cfg = report_settings()
    endpoint = base.rstrip('/') + path
    breaker = circuit(endpoint, cfg.report_breaker_failures, cfg.report_breaker_cooldown)
    ticket = breaker.begin()
    available = False
    try:
        with httpx.Client(timeout=settings().integration_timeout, follow_redirects=False) as client:
            def fetch(params):
                nonlocal available
                response = client.get(endpoint, params=params, headers={'Authorization': 'Bearer ' + token})
                if response.status_code != 200:
                    available = response.status_code in (401, 403)
                    raise HTTPException(503, f'{source.capitalize()} report source is unavailable or denied access')
                try:
                    return response.json()
                except ValueError:
                    raise HTTPException(503, f'{source.capitalize()} report source returned invalid JSON')

            yield fetch
        available = True
    except httpx.HTTPError:
        raise HTTPException(503, f'{source.capitalize()} report source could not be reached')
    finally:
        breaker.complete(ticket, available)


def threat_trend(token, start, end):
    with upstream(report_settings().threats_url, '/Tamer-Lammam/threats/analytics/severity-trend',
                  'threats', token) as fetch:
        try:
            return SeverityTrend.model_validate(fetch({'start': start.isoformat(), 'end': end.isoformat()}))
        except ValidationError:
            raise HTTPException(503, 'Threats analytics source returned an invalid trend')


def records(source, token):
    cfg, report_cfg = settings(), report_settings()
    sources = {
        'users': (cfg.users_url, '/Joseph-Ghanem/users', {}),
        'assets': (cfg.assets_url, '/Joseph-Ghanem/assets', {'criticality': str, 'asset_type': str}),
        'incidents': (cfg.incidents_url, '/Joseph-Ghanem/incidents', {'severity': str, 'status': str}),
        'threats': (report_cfg.threats_url, '/Tamer-Lammam/threats', {'severity': str, 'threat_type': str, 'date_added': str}),
        'logs': (report_cfg.logs_url, '/Tamer-Lammam/logs', {'action': str}),
        'vulnerabilities': (report_cfg.vulnerabilities_url, report_cfg.vulnerabilities_path, {'severity': str, 'status': str}),
    }
    base, path, required = sources[source]
    output, seen, offset = [], set(), 0
    with upstream(base, path, source, token) as fetch:
        while True:
            page = fetch({'limit': 200, 'offset': offset})
            if not isinstance(page, list) or len(page) > 200:
                raise HTTPException(503, f'{source.capitalize()} report source returned an invalid page')
            for row in page:
                if (not isinstance(row, dict) or type(row.get('id')) is not int or row['id'] <= 0
                        or row['id'] in seen or any(not isinstance(row.get(key), kind) for key, kind in required.items())):
                    raise HTTPException(503, f'{source.capitalize()} report source returned invalid or repeated records')
                seen.add(row['id'])
                output.append(row)
            if len(page) < 200:
                return output
            offset += len(page)

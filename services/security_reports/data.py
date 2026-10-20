"""Read authorized, paginated service APIs; never substitute invented data."""
from functools import lru_cache

import httpx
from fastapi import HTTPException
from pydantic_settings import BaseSettings, SettingsConfigDict

from shared.config import ROOT, settings


class ReportSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / '.env', extra='ignore')
    threats_url: str = 'http://127.0.0.1:8004'
    logs_url: str = 'http://127.0.0.1:8005'
    vulnerabilities_url: str = 'http://127.0.0.1:8007'
    vulnerabilities_path: str = '/Joe-Dib/vulnerabilities'


@lru_cache
def report_settings():
    return ReportSettings()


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
    if not base or not path:
        raise HTTPException(503, f'{source.capitalize()} report source is not configured')
    if not base.startswith(('http://', 'https://')) or not path.startswith('/') or path.startswith('//'):
        raise HTTPException(503, f'{source.capitalize()} report source configuration is invalid')
    output, seen, offset = [], set(), 0
    try:
        with httpx.Client(timeout=cfg.integration_timeout, follow_redirects=False) as client:
            while True:
                response = client.get(base.rstrip('/') + path, params={'limit': 200, 'offset': offset},
                                      headers={'Authorization': 'Bearer ' + token})
                if response.status_code != 200:
                    raise HTTPException(503, f'{source.capitalize()} report source is unavailable or denied access')
                try:
                    page = response.json()
                except ValueError:
                    raise HTTPException(503, f'{source.capitalize()} report source returned invalid JSON')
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
    except httpx.HTTPError:
        raise HTTPException(503, f'{source.capitalize()} report source could not be reached')

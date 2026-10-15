import httpx
from fastapi import HTTPException
from shared.config import PREFIX, settings


def internal_get(base, path, params=None, token=None):
    cfg = settings()
    headers = {'X-Service-Key': cfg.service_secret}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    try:
        with httpx.Client(timeout=cfg.integration_timeout) as client:
            response = client.get(f'{base.rstrip("/")}{PREFIX}/internal{path}', params=params, headers=headers)
    except httpx.HTTPError:
        raise HTTPException(503, 'Required service is unavailable')
    if response.status_code == 401 and path == '/identity':
        raise HTTPException(401, 'Invalid token or inactive account')
    if response.status_code == 404:
        raise HTTPException(404, 'Related record not found')
    if response.status_code != 200:
        raise HTTPException(503, 'Required service rejected the request')
    try:
        payload = response.json()
    except ValueError:
        raise HTTPException(503, 'Required service returned invalid JSON')
    if not isinstance(payload, dict):
        raise HTTPException(503, 'Required service returned an invalid response')
    return payload


def lookup_user(user_id):
    return internal_get(settings().users_url, f'/users/{user_id}')


def lookup_asset(asset_id):
    return internal_get(settings().assets_url, f'/assets/{asset_id}')


def related_asset(asset_id, analyst_id):
    return internal_get(settings().incidents_url, f'/assets/{asset_id}/access', {'analyst_id': analyst_id})['allowed']

import secrets
from datetime import timedelta

import jwt
from fastapi import HTTPException, Request
from pwdlib import PasswordHash
from shared.config import settings
from shared.models import now

passwords = PasswordHash.recommended()
DUMMY_HASH = passwords.hash('constant-work-for-unknown-user-not-a-real-password')


def make_token(user_id):
    cfg = settings()
    start = now()
    return jwt.encode({'sub': str(user_id), 'iat': start, 'exp': start + timedelta(minutes=cfg.token_minutes), 'iss': cfg.jwt_issuer, 'aud': cfg.jwt_audience}, cfg.jwt_secret, algorithm='HS256')


def token_subject(token):
    cfg = settings()
    try:
        claims = jwt.decode(token, cfg.jwt_secret, algorithms=['HS256'], audience=cfg.jwt_audience, issuer=cfg.jwt_issuer, options={'require': ['exp', 'sub', 'iat', 'iss', 'aud']})
        return int(claims['sub'])
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(401, 'Invalid or expired access token', headers={'WWW-Authenticate': 'Bearer'})


def bearer(request: Request, optional=False):
    value = request.headers.get('Authorization', '')
    if not value and optional:
        return None
    scheme, _, token = value.partition(' ')
    if scheme.lower() != 'bearer' or not token:
        raise HTTPException(401, 'Bearer authentication required', headers={'WWW-Authenticate': 'Bearer'})
    return token


def service_auth(request: Request):
    supplied = request.headers.get('X-Service-Key', '')
    if not secrets.compare_digest(supplied.encode(), settings().service_secret.encode()):
        raise HTTPException(401, 'Invalid service credential')

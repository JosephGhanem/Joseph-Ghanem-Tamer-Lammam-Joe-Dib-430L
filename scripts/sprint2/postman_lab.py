"""Loopback-only HTTP demonstrations backed by a disposable lab database."""
import asyncio
import os

from fastapi import Request
from sqlalchemy.exc import OperationalError
from uvicorn import Config, Server

from services.assets.main import app as assets
from services.incidents.main import app as incidents
from services.users_identity.main import app as users
from shared.db import SessionLocal, engine, get_db
from shared.models import Role, User
from shared.security import passwords


def demo_db(request: Request):
    scenario = request.headers.get('X-Lab-Scenario')
    if scenario == 'unexpected':
        raise RuntimeError('Synthetic fault for the 500 demonstration')
    if scenario == 'unavailable':
        raise OperationalError(None, None, RuntimeError('Synthetic database outage'))
    yield from get_db()


async def serve():
    servers = []
    for port, app in [(8301, users), (8302, assets), (8303, incidents)]:
        app.dependency_overrides[get_db] = demo_db
        servers.append(Server(Config(app, host='127.0.0.1', port=port, lifespan='off')))
    await asyncio.gather(*(server.serve() for server in servers))


if __name__ == '__main__':
    name = engine.url.database or ''
    if not name.startswith('joseph_435_postman_'):
        raise SystemExit('A dedicated joseph_435_postman_* database is required')
    with SessionLocal.begin() as db:
        hashed = passwords.hash(os.environ['LAB_PASSWORD'])
        for username, role in [('labadmin', Role.ADMIN), ('labemployee', Role.EMPLOYEE)]:
            db.add(User(username=username, email=username + '@example.com', full_name=username,
                        password_hash=hashed, department='Lab', role=role.value))
    asyncio.run(serve())

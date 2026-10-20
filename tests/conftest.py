import os
import pytest

# Refuse direct pytest against an unspecified or non-disposable database.
if not os.environ.get('TEST_DATABASE', '').startswith('joseph_435_test_'):
    raise RuntimeError('Use python -m scripts.run_tests (creates a disposable PostgreSQL database)')

from sqlalchemy.engine import make_url
if make_url(os.environ['DATABASE_URL']).database != os.environ['TEST_DATABASE']:
    raise RuntimeError('Refusing to test against a database other than TEST_DATABASE')

from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import text
from shared import auth, clients
from shared.config import PREFIX, settings
from shared.db import SessionLocal
from shared.models import Base, Role, User
from shared.security import make_token, passwords
from services.users_identity.main import app as users_app
from services.assets.main import app as assets_app
from services.incidents.main import app as incidents_app

PASSWORD = 'Correct-Horse-123!'


@pytest.fixture()
def system(monkeypatch):
    with SessionLocal() as db:
        names = ', '.join('"'+table.name+'"' for table in Base.metadata.sorted_tables)
        db.execute(text(f'TRUNCATE {names} RESTART IDENTITY CASCADE'))
        db.commit()
        ids = {}
        hashed = passwords.hash(PASSWORD)
        for name, role in [('admin', Role.ADMIN), ('analyst', Role.ANALYST), ('otheranalyst', Role.ANALYST), ('employee', Role.EMPLOYEE), ('otheremployee', Role.EMPLOYEE), ('auditor', Role.AUDITOR)]:
            user = User(username=name, email=name+'@example.com', full_name=name, password_hash=hashed, department='Security', role=role.value)
            db.add(user)
            db.flush()
            ids[name] = user.id
        db.commit()
    with TestClient(users_app) as users, TestClient(assets_app) as assets, TestClient(incidents_app) as incidents:
        mapping = {settings().users_url: users, settings().assets_url: assets, settings().incidents_url: incidents}
        def internal(base, path, params=None, token=None):
            headers = {'X-Service-Key': settings().service_secret}
            if token:
                headers['Authorization'] = 'Bearer '+token
            response = mapping[base].get(PREFIX+'/internal'+path, params=params, headers=headers)
            if response.status_code != 200:
                raise HTTPException(response.status_code, response.json().get('message', 'Internal request failed'))
            return response.json()
        monkeypatch.setattr(clients, 'internal_get', internal)
        monkeypatch.setattr(auth, 'internal_get', internal)
        yield {'users': users, 'assets': assets, 'incidents': incidents, 'ids': ids, 'headers': {name: {'Authorization': 'Bearer '+make_token(value)} for name, value in ids.items()}}


@pytest.fixture()
def prepared(system):
    s = system
    response = s['assets'].post(PREFIX+'/assets', headers=s['headers']['admin'], json={'name':'Server One','asset_type':'Server','ip_address':'10.0.0.10','owner_id':s['ids']['employee'],'department':'IT','criticality':'High'})
    assert response.status_code == 201, response.text
    s['asset'] = response.json()
    response = s['incidents'].post(PREFIX+'/incidents', headers=s['headers']['employee'], json={'title':'Suspicious access','description':'Repeated authentication failures','category':'Unauthorized access','severity':'High','reporter_id':s['ids']['employee'],'asset_id':s['asset']['id']})
    assert response.status_code == 201, response.text
    s['incident'] = response.json()
    return s

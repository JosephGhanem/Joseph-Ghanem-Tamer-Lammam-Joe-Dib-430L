"""UTC wire values must survive persistence and retries on non-UTC databases."""
from datetime import timedelta

from fastapi.testclient import TestClient
from sqlalchemy import text

from services.audit_logging.main import app as logs_app
from shared.config import settings
from shared.db import SessionLocal
from tests.conftest import PASSWORD


def test_database_timestamp_roundtrip_is_utc():
    with SessionLocal() as db:
        assert db.scalar(text('SHOW timezone')) == 'UTC'
        timestamp = db.scalar(text("SELECT TIMESTAMPTZ '2026-10-17 00:30:00+03'"))
    assert timestamp.utcoffset() == timedelta(0)
    assert timestamp.isoformat() == '2026-10-16T21:30:00+00:00'


def test_user_create_and_retrieve_have_identical_timestamp_strings(system):
    response = system['users'].post('/Joseph-Ghanem/users/register', json={
        'full_name': 'UTC roundtrip', 'username': 'utc_roundtrip',
        'email': 'utc_roundtrip@example.com', 'password': PASSWORD, 'department': 'Test',
    })
    assert response.status_code == 201
    created = response.json()
    fetched = system['users'].get('/Joseph-Ghanem/users/utc_roundtrip',
                                  headers=system['headers']['admin'])
    assert fetched.status_code == 200
    assert created == fetched.json()
    assert created['created_at'].endswith('Z')


def test_audit_non_utc_input_keeps_utc_date_and_identical_replay(system):
    payload = {
        'user_id': system['ids']['employee'], 'action': 'timezone_regression',
        'description': 'UTC date boundary', 'severity': 'Information',
        'related_service': 'users', 'timestamp': '2026-10-17T00:30:00+03:00',
    }
    headers = {'X-Service-Key': settings().service_secret,
               'Idempotency-Key': 'timezone-regression'}
    with TestClient(logs_app) as logs:
        created = logs.post('/Tamer-Lammam/logs', headers=headers, json=payload)
        assert created.status_code == 201
        record = created.json()
        assert record['timestamp'] == '2026-10-16T21:30:00Z'
        replay = logs.post('/Tamer-Lammam/logs', headers=headers, json=payload)
        assert replay.status_code == 200
        assert replay.json() == record
        for date, expected in [('2026-10-16', [record]), ('2026-10-17', [])]:
            response = logs.get('/Tamer-Lammam/logs/search', params={'date': date},
                                headers=system['headers']['auditor'])
            assert response.status_code == 200
            assert response.json() == expected

"""Every service must persist authentication denials without leaking credentials."""
import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import OperationalError

from scripts.check_team_integration import SERVICES
from shared.db import SessionLocal
from shared.models import OutboxEvent


@pytest.mark.parametrize('service', list(SERVICES))
@pytest.mark.parametrize('authorization', [None, 'Basic private-credential', 'Bearer invalid-private-token'])
def test_authentication_denial_is_audited_once_per_service(system, service, authorization):
    from importlib import import_module

    module, prefix = SERVICES[service]
    app = import_module(f'services.{module}.main').app
    route = {'users': '/users', 'threats': '/threats', 'logs': '/logs',
             'reports': '/reports/summary', 'notifications': '/notifications/search'}.get(service, '/' + service)
    headers = {'Authorization': authorization} if authorization else {}
    with TestClient(app) as client:
        response = client.get(prefix + route, headers=headers)
    assert response.status_code == 401
    with SessionLocal() as db:
        events = db.scalars(select(OutboxEvent).where(
            OutboxEvent.source_service == service,
            OutboxEvent.target == 'audit')).all()
        assert len(events) == 1
        payload = events[0].payload
        assert payload['action'] == 'authentication_rejected'
        assert payload['user_id'] is None
        assert payload['severity'] == 'Warning'
        assert 'private' not in json.dumps(payload)


def test_failed_login_keeps_one_specific_event(system):
    response = system['users'].post('/Joseph-Ghanem/users/login', json={
        'identifier': 'employee', 'password': 'wrong-private-password'})
    assert response.status_code == 401
    with SessionLocal() as db:
        events = db.scalars(select(OutboxEvent).where(OutboxEvent.target == 'audit')).all()
        assert len(events) == 1
        assert events[0].payload['action'] == 'login_failed'
        assert events[0].payload['user_id'] == system['ids']['employee']
        assert 'private' not in json.dumps(events[0].payload)


def test_authentication_denial_fails_closed_when_logging_is_unavailable(system, monkeypatch):
    from shared import errors

    def unavailable():
        raise OperationalError('unavailable', {}, Exception('offline'))

    monkeypatch.setattr(errors, 'audit_session', unavailable)
    response = system['users'].get('/Joseph-Ghanem/users')
    assert response.status_code == 503
    assert response.json() == {'status': 'error', 'message': 'Security logging is unavailable'}

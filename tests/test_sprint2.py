from types import SimpleNamespace

from fastapi.testclient import TestClient
from pydantic import ValidationError
import pytest
from sqlalchemy.exc import OperationalError

from services.assets.main import app as assets
from services.incidents.main import app as incidents
from services.users_identity.main import app as users
from services.users_identity import rate_limit
from shared.config import PREFIX, Settings
from shared.db import get_db
from tests.conftest import PASSWORD


@pytest.mark.parametrize(
    'service, app, path',
    [('users_identity', users, '/users'), ('assets', assets, '/assets'), ('incidents', incidents, '/incidents')],
    ids=['users_identity', 'assets', 'incidents'],
)
def test_error_contract(service, app, path, system, monkeypatch):
    client = system['users' if service == 'users_identity' else service]
    create_path = PREFIX + path + ('/register' if app is users else '')
    protected = PREFIX + path
    missing = protected + ('/missing-user' if app is users else '/999999')
    assert client.post(create_path, headers={**system['headers']['admin'], 'Content-Type': 'application/json'},
                       content='{').json() == {'status': 'error', 'message': 'Malformed JSON request'}
    assert client.post(create_path, headers={**system['headers']['admin'], 'Content-Type': 'application/json'},
                       content='{').status_code == 400
    assert client.get(protected).status_code == 401
    forbidden = client.post(protected, headers=system['headers']['analyst'], json={}) if app is not users else client.get(
        protected, headers=system['headers']['employee'])
    assert forbidden.status_code == 403
    assert client.get(missing, headers=system['headers']['admin']).status_code == 404

    def unavailable():
        raise OperationalError('private SQL', {}, RuntimeError('private connection details'))

    def unexpected():
        raise RuntimeError('private internal details')

    with TestClient(app, raise_server_exceptions=False) as fault_client:
        for status, override, message in [
            (500, unexpected, 'Internal server error'),
            (503, unavailable, 'Database operation is unavailable'),
        ]:
            monkeypatch.setitem(app.dependency_overrides, get_db, override)
            result = fault_client.get(protected, headers=system['headers']['admin'])
            assert result.status_code == status
            assert result.json() == {'status': 'error', 'message': message}


def test_users_identity_rate_limit(system, monkeypatch):
    clock = SimpleNamespace(now=0)
    monkeypatch.setattr(rate_limit, 'limiter', rate_limit.AuthenticationLimiter(lambda: clock.now))
    monkeypatch.setattr(rate_limit, 'settings', lambda: SimpleNamespace(auth_rate_limit=2, auth_rate_window_seconds=10))
    client = system['users']
    path = PREFIX + '/users/login'
    body = {'identifier': 'employee', 'password': PASSWORD}
    assert client.post(path, json=body).status_code == 200
    assert client.post(path, json={**body, 'password': 'Incorrect-password!'}).status_code == 401
    response = client.post(path, json=body)
    assert response.status_code == 429
    assert response.headers['Retry-After'] == '10'
    clock.now = 10
    assert client.post(path, json=body).status_code == 200


def test_users_identity_secret_validation(tmp_path, monkeypatch):
    for name in ('DATABASE_URL', 'JWT_SECRET', 'SERVICE_SECRET'):
        monkeypatch.delenv(name)
    values = {'database_url': 'postgresql+psycopg://user@localhost/test',
              'jwt_secret': 'j' * 40, 'service_secret': 's' * 40}
    for name, value in values.items():
        (tmp_path / name).write_text(value)
    assert Settings(_env_file=None, _secrets_dir=tmp_path).jwt_secret == values['jwt_secret']
    (tmp_path / 'jwt_secret').write_text('private')
    with pytest.raises(ValidationError) as exc:
        Settings(_env_file=None, _secrets_dir=tmp_path)
    assert 'input_value' not in str(exc.value)


def test_assets_history_pagination(prepared):
    client = prepared['assets']
    headers = prepared['headers']['admin']
    path = f"{PREFIX}/assets/{prepared['asset']['id']}"
    assert client.put(path, headers=headers, json={'department': 'Operations'}).status_code == 200
    first = client.get(path + '/history?limit=1', headers=headers).json()
    second = client.get(path + '/history?limit=1&offset=1', headers=headers).json()
    assert first[0]['action'] == 'created'
    assert second[0]['action'] == 'updated'
    assert client.get(path + '/history?limit=201', headers=headers).status_code == 422


def test_incidents_assigned_asset_visibility(prepared):
    client = prepared['incidents']
    path = f"{PREFIX}/incidents/{prepared['incident']['id']}/assign"
    assert client.put(path, headers=prepared['headers']['admin'],
                      json={'analyst_id': prepared['ids']['analyst']}).status_code == 200
    related = prepared['assets'].get(PREFIX + '/assets/search', headers=prepared['headers']['analyst'])
    unrelated = prepared['assets'].get(PREFIX + '/assets/search', headers=prepared['headers']['otheranalyst'])
    assert [asset['id'] for asset in related.json()] == [prepared['asset']['id']]
    assert unrelated.json() == []

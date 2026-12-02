"""PostgreSQL behavioral checks for Joe's services and cross-service contracts."""
from concurrent.futures import ThreadPoolExecutor
import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from services.vulnerabilities.main import app as vulnerabilities_app
from services.notifications.main import app as notifications_app
from services.notifications.models import Notification, NotificationReceipt
from services.playbooks.main import app as playbooks_app
from services.playbooks.models import ActionHistory
from shared.config import settings
from shared.db import SessionLocal
from shared.models import OutboxEvent

P = '/Joe-Dib'
PLAYBOOK = {'name': 'Contain synthetic malware', 'description': 'Test procedure', 'incident_category': 'Malware', 'severity': 'High'}


@pytest.fixture
def joe(prepared):
    with TestClient(vulnerabilities_app) as v, TestClient(notifications_app) as n, TestClient(playbooks_app) as p:
        yield {**prepared, 'v': v, 'n': n, 'p': p}


def vuln(s, **changes):
    return {'title': 'Synthetic CVE', 'description': 'Lab only', 'cve_identifier': 'CVE-2026-10001',
            'cvss_score': 9.1, 'severity': 'Critical', 'asset_id': s['asset']['id'], 'discovery_source': 'Test scanner', **changes}


def notification(s, **changes):
    return {'user_id': s['ids']['employee'], 'title': 'Synthetic alert', 'message': 'Test notification',
            'notification_type': 'Security Alert', 'severity': 'High', **changes}


def request(s, service, method, path, role='admin', body=None, expected=200):
    response = s[service].request(method, P + path, headers=s['headers'][role], **({'json': body} if body is not None else {}))
    assert response.status_code == expected, response.text
    return response.json() if expected != 204 else None


@pytest.mark.parametrize('role,write,read,update', [('admin',201,200,200), ('analyst',403,200,200), ('auditor',403,200,403), ('employee',403,403,403)])
def test_vulnerability_permissions(joe, role, write, read, update):
    s = joe
    record = request(s, 'v', 'POST', '/vulnerabilities', body=vuln(s), expected=201)
    request(s, 'v', 'POST', '/vulnerabilities', role, vuln(s), write)
    request(s, 'v', 'GET', '/vulnerabilities', role, expected=read)
    request(s, 'v', 'GET', '/vulnerabilities/search?severity=Critical', role, expected=read)
    request(s, 'v', 'GET', f'/vulnerabilities/{record["id"]}', role, expected=read)
    request(s, 'v', 'PUT', f'/vulnerabilities/{record["id"]}', role, {'description': 'Reviewed'}, update)
    request(s, 'v', 'DELETE', f'/vulnerabilities/{record["id"]}', role, expected=204 if role == 'admin' else 403)


def test_vulnerability_lifecycle_validation_and_reference(joe):
    s = joe
    for invalid in [vuln(s, cvss_score=10.1), vuln(s, cvss_score=-1), vuln(s, cvss_score=1.23),
                    vuln(s, cve_identifier='invalid'), vuln(s, title=' '), vuln(s, severity='Urgent'), {}, vuln(s, status='Closed')]:
        request(s, 'v', 'POST', '/vulnerabilities', body=invalid, expected=400)
    request(s, 'v', 'POST', '/vulnerabilities', body=vuln(s, asset_id=999999), expected=404)
    record = request(s, 'v', 'POST', '/vulnerabilities', body=vuln(s), expected=201)
    path = f'/vulnerabilities/{record["id"]}'
    for invalid in [{}, {'description': None}]:
        request(s, 'v', 'PUT', path, body=invalid, expected=400)
    request(s, 'v', 'PUT', path, body={'status': 'Closed'}, expected=409)
    request(s, 'v', 'PUT', path, body={'resolved_at': '2000-01-01T00:00:00Z'}, expected=400)
    for status in ['Under Investigation', 'In Progress', 'Resolved', 'Closed']:
        result = request(s, 'v', 'PUT', path, 'analyst', {'status': status})
        assert (result['resolved_at'] is not None) == (status in ('Resolved', 'Closed'))
    request(s, 'v', 'PUT', path, body={'status': 'Open'}, expected=409)
    found = request(s, 'v', 'GET', '/vulnerabilities/search?cve_identifier=cve-2026-10001&status=Closed')
    assert [r['id'] for r in found] == [record['id']]
    assert request(s, 'v', 'GET', '/vulnerabilities?offset=1') == []
    request(s, 'v', 'GET', '/vulnerabilities/999999', expected=404)
    with SessionLocal() as db:
        assert db.scalar(select(OutboxEvent).where(OutboxEvent.target == 'notification', OutboxEvent.source_service == 'vulnerabilities'))


@pytest.mark.parametrize('role', ['admin', 'analyst', 'employee', 'auditor'])
def test_notification_scope_and_roles(joe, role):
    s = joe
    own = request(s, 'n', 'POST', '/notifications', body=notification(s, user_id=s['ids'][role]), expected=201)
    other = request(s, 'n', 'POST', '/notifications', body=notification(s, user_id=s['ids']['otheremployee']), expected=201)
    request(s, 'n', 'POST', '/notifications', role, notification(s), 201 if role == 'admin' else 403)
    request(s, 'n', 'GET', f'/notifications/{own["id"]}', role)
    request(s, 'n', 'GET', f'/notifications/{other["id"]}', role, expected=200 if role in ('admin','auditor') else 403)
    request(s, 'n', 'GET', f'/notifications/user/{s["ids"]["otheremployee"]}', role, expected=200 if role in ('admin','auditor') else 403)
    request(s, 'n', 'PUT', f'/notifications/{own["id"]}/read', role, expected=403 if role == 'auditor' else 200)
    result = request(s, 'n', 'GET', '/notifications/search', role, expected=403 if role == 'employee' else 200)
    if role == 'analyst':
        assert all(r['user_id'] == s['ids']['analyst'] for r in result)
    request(s, 'n', 'DELETE', f'/notifications/{own["id"]}', role, expected=204 if role == 'admin' else 403)


def test_notification_receipt_concurrency_and_deleted_replay(joe):
    s = joe
    headers = {'X-Service-Key': settings().service_secret, 'Idempotency-Key': 'same-delivery'}
    def deliver():
        return s['n'].post(P + '/notifications', json=notification(s), headers=headers)
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(lambda _: deliver(), range(2)))
    assert sorted(r.status_code for r in responses) == [200, 201]
    ids = {r.json()['id'] for r in responses}
    assert len(ids) == 1
    assert s['n'].post(P + '/notifications', json=notification(s, title='Different'), headers=headers).status_code == 409
    record_id = ids.pop()
    first = request(s, 'n', 'PUT', f'/notifications/{record_id}/read', 'employee')
    second = request(s, 'n', 'PUT', f'/notifications/{record_id}/read', 'employee')
    assert first['read_at'] == second['read_at']
    request(s, 'n', 'DELETE', f'/notifications/{record_id}', expected=204)
    assert deliver().json()['deleted'] is True
    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(Notification)) == 0
        assert db.get(NotificationReceipt, 'same-delivery') is not None
    request(s, 'n', 'GET', '/notifications/999999', expected=404)
    request(s, 'n', 'GET', f'/notifications/user/{s["ids"]["otheremployee"]}') == []
    assert s['n'].post(P + '/notifications', json=notification(s), headers={'X-Service-Key': settings().service_secret}).status_code == 400
    assert s['n'].post(P + '/notifications', json=notification(s), headers={'X-Service-Key': 'wrong'}).status_code == 401


def test_playbook_order_assignment_completion_and_history(joe):
    s = joe
    playbook = request(s, 'p', 'POST', '/playbooks', body=PLAYBOOK, expected=201)
    path = f'/playbooks/{playbook["id"]}'
    def add(step, role='admin', expected=201):
        return request(s, 'p', 'POST', path + '/actions', role,
                       {'description': f'Step {step}', 'step_number': step, 'assigned_user_id': s['ids']['analyst']}, expected)
    add(2, expected=409)
    one, two = add(1), add(2, 'analyst')
    add(2, expected=409)
    request(s, 'p', 'PUT', f'/actions/{two["id"]}/status', 'analyst', {'status':'In Progress'}, 409)
    request(s, 'p', 'PUT', f'/actions/{one["id"]}/status', 'otheranalyst', {'status':'In Progress'}, 403)
    request(s, 'p', 'PUT', f'/actions/{one["id"]}/status', body={'status':'Completed'}, expected=409)
    for action in (one, two):
        action_path = f'/actions/{action["id"]}/status'
        request(s, 'p', 'PUT', action_path, 'analyst', {'status': 'In Progress'})
        request(s, 'p', 'PUT', action_path, 'analyst', {'status': 'Completed', 'completed_at': '2000-01-01T00:00:00Z'}, 400)
        complete = request(s, 'p', 'PUT', action_path, 'analyst', {'status':'Completed'})
        assert complete['completed_at'] is not None
        request(s, 'p', 'PUT', action_path, body={'status':'Pending'}, expected=409)
    detail = request(s, 'p', 'GET', path, 'auditor')
    assert detail['completion_percent'] == 100
    assert [a['step_number'] for a in detail['actions']] == [1, 2]
    assert [h['status'] for h in detail['actions'][0]['history']] == ['Pending', 'In Progress', 'Completed']
    request(s, 'p', 'DELETE', path, expected=204)
    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(ActionHistory)) == 6
    request(s, 'p', 'GET', path, expected=404)


@pytest.mark.parametrize('role', ['admin','analyst','auditor','employee'])
def test_playbook_roles(joe, role):
    s = joe
    record = request(s, 'p', 'POST', '/playbooks', body=PLAYBOOK, expected=201)
    path = f'/playbooks/{record["id"]}'
    request(s, 'p', 'POST', '/playbooks', role, PLAYBOOK, 201 if role == 'admin' else 403)
    request(s, 'p', 'GET', '/playbooks', role, expected=403 if role == 'employee' else 200)
    request(s, 'p', 'GET', path, role, expected=403 if role == 'employee' else 200)
    action = request(s, 'p', 'POST', path + '/actions', body={'description': 'First', 'step_number': 1}, expected=201)
    request(s, 'p', 'POST', path + '/actions', role, {'description': 'Second', 'step_number': 2}, 201 if role in ('admin','analyst') else 403)
    request(s, 'p', 'PUT', f'/actions/{action["id"]}/status', role,
            {'assigned_user_id': s['ids']['analyst']}, 200 if role in ('admin','analyst') else 403)
    request(s, 'p', 'DELETE', path, role, expected=204 if role == 'admin' else 403)


def test_missing_auth_and_cross_service_delivery(joe, monkeypatch):
    from scripts.deliver_events import deliver
    from services.audit_logging.main import app as logs_app
    from services.audit_logging.models import AuditLog
    from services.security_reports.main import app as reports_app
    from services.security_reports.data import report_settings
    s = joe
    for service, route in [('v','/vulnerabilities'), ('n','/notifications/1'), ('p','/playbooks')]:
        assert s[service].get(P + route).status_code == 401
    request(s, 'v', 'POST', '/vulnerabilities', body=vuln(s), expected=201)
    s['incidents'].put(f'/Joseph-Ghanem/incidents/{s["incident"]["id"]}/assign',
                       headers=s['headers']['admin'], json={'analyst_id': s['ids']['analyst']}).raise_for_status()
    monkeypatch.setattr(settings(), 'notification_url', 'http://notification/Joe-Dib/notifications')
    monkeypatch.setattr(settings(), 'audit_url', 'http://audit/Tamer-Lammam/logs')
    original = httpx.Client
    with TestClient(logs_app) as logs, TestClient(reports_app) as reports:
        def transport(req):
            if req.url.host in ('notification','audit'):
                client = s['n'] if req.url.host == 'notification' else logs
                r = client.post(req.url.path, content=req.content, headers=dict(req.headers))
            else:
                r = s['v'].get(req.url.path + '?' + req.url.query.decode(), headers=dict(req.headers))
            return httpx.Response(r.status_code, content=r.content)
        monkeypatch.setattr(httpx, 'Client', lambda **kw: original(transport=httpx.MockTransport(transport), **kw))
        assert deliver()['failed'] == 0
        assert deliver()['failed'] == 0
        with SessionLocal() as db:
            assert db.scalar(select(Notification).where(Notification.notification_type == 'Incident Assignment'))
            assert db.scalar(select(Notification).where(Notification.notification_type == 'Vulnerability Alert'))
            assert db.scalar(select(AuditLog).where(AuditLog.action == 'vulnerability_created'))
        monkeypatch.setattr(report_settings(), 'vulnerabilities_url', 'http://vulnerability')
        monkeypatch.setattr(report_settings(), 'vulnerabilities_path', P + '/vulnerabilities')
        r = reports.get('/Tamer-Lammam/reports/vulnerabilities', headers=s['headers']['auditor'])
        assert r.status_code == 200, r.text
        assert r.json()['total_vulnerabilities'] == 1


@pytest.mark.parametrize('key,bases', [('v', ('users', 'assets')), ('n', ('users',))])
def test_sprint2_readiness(joe, monkeypatch, key, bases):
    original = httpx.Client
    config = settings()
    seen = []

    def health(request):
        seen.append(str(request.url))
        return httpx.Response(200, json={'status': 'ok'})

    monkeypatch.setattr(httpx, 'Client',
                        lambda **kw: original(transport=httpx.MockTransport(health), **kw))
    client = joe[key]
    response = client.get(P + '/ready')
    assert response.status_code == 200
    assert response.json()['checks'] == dict.fromkeys(('database', *bases), 'ready')
    assert seen == [getattr(config, name + '_url') + '/Joseph-Ghanem/health' for name in bases]

    def offline(request):
        raise httpx.ConnectError('fixture', request=request)

    monkeypatch.setattr(httpx, 'Client',
                        lambda **kw: original(transport=httpx.MockTransport(offline), **kw))
    response = client.get(P + '/ready')
    assert response.status_code == 503
    assert response.json()['checks'] == {'database': 'ready', **dict.fromkeys(bases, 'unavailable')}
    assert client.get(P + '/health').status_code == 200


def test_workflow_alerts_threshold_ownership_and_concurrent_deduplication(joe, monkeypatch):
    from datetime import timedelta
    from services.notifications.overdue import WorkflowSettings
    from shared.models import now

    monkeypatch.setattr('services.notifications.overdue.workflow_settings',
                        lambda: WorkflowSettings(joe_overdue_minutes=10))
    older = request(joe, 'n', 'POST', '/notifications', body=notification(joe, severity='Critical'), expected=201)
    seen = request(joe, 'n', 'POST', '/notifications', body=notification(joe, severity='Critical'), expected=201)
    request(joe, 'n', 'POST', '/notifications', body=notification(joe, severity='Critical'), expected=201)
    request(joe, 'n', 'PUT', f'/notifications/{seen["id"]}/read', 'employee')
    with SessionLocal() as db:
        for item in (older, seen):
            db.get(Notification, item['id']).created_at = now() - timedelta(minutes=11)
        db.commit()
    url = '/notifications/workflow-alerts/scan'
    request(joe, 'n', 'POST', url, 'analyst', expected=403)
    with ThreadPoolExecutor(max_workers=2) as executor:
        scans = list(executor.map(lambda _: request(joe, 'n', 'POST', url), range(2)))
    assert sorted(scan['created'] for scan in scans) == [0, 1]
    assert all(scan['threshold_minutes'] == 10 for scan in scans)
    owned = request(joe, 'n', 'GET', f'/notifications/user/{joe["ids"]["employee"]}', 'employee')
    reminders = [row for row in owned if row['notification_type'] == 'System Notification']
    assert len(reminders) == 1 and f'#{older["id"]}' in reminders[0]['message']
    request(joe, 'n', 'GET', f'/notifications/{reminders[0]["id"]}', 'otheremployee', expected=403)
    request(joe, 'n', 'DELETE', f'/notifications/{reminders[0]["id"]}', expected=204)
    assert request(joe, 'n', 'POST', url)['created'] == 0


def test_playbook_recommendation_matches_category_and_severity(joe):
    entry = request(joe, 'p', 'POST', '/playbooks', body=PLAYBOOK, expected=201)
    request(joe, 'p', 'POST', '/playbooks', body={**PLAYBOOK, 'severity': 'Low'}, expected=201)
    route = '/playbooks/recommendations'
    assert [item['id'] for item in request(joe, 'p', 'GET', route + '?category=%20MALWARE%20&severity=High',
                                           'analyst')] == [entry['id']]
    assert request(joe, 'p', 'GET', route + '?category=Unknown&severity=High') == []
    request(joe, 'p', 'GET', route + '?category=%20&severity=High', expected=400)
    request(joe, 'p', 'GET', route + '?category=Malware&severity=High', 'employee', expected=403)

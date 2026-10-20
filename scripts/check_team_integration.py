"""Check all nine services over real HTTP using disposable PostgreSQL and ports.

No existing app processes, credentials, or development records are used. A safe
summary is saved under _local; the temporary database and processes are removed.
"""
import json
import os
import secrets
import socket
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4

import httpx
import psycopg
from psycopg import sql
from sqlalchemy import URL

ROOT = Path(__file__).resolve().parents[1]
SERVICES = {
    'users': ('users_identity', '/Joseph-Ghanem'),
    'assets': ('assets', '/Joseph-Ghanem'),
    'incidents': ('incidents', '/Joseph-Ghanem'),
    'threats': ('threat_intelligence', '/Tamer-Lammam'),
    'logs': ('audit_logging', '/Tamer-Lammam'),
    'reports': ('security_reports', '/Tamer-Lammam'),
    'vulnerabilities': ('vulnerabilities', '/Joe-Dib'),
    'notifications': ('notifications', '/Joe-Dib'),
    'playbooks': ('playbooks', '/Joe-Dib'),
}


def main():
    directory = ROOT / '_local' / ('team-integration-' + uuid4().hex[:8])
    directory.mkdir(parents=True, mode=0o700)
    database = 'joseph_435_integration_' + uuid4().hex[:12]
    database_timezone = os.environ.get('TEST_DATABASE_TIMEZONE', 'Asia/Beirut')
    processes, logs, reservations, running = [], [], {}, {}
    created_database = False
    engine = None
    checks = []
    try:
        with psycopg.connect(host='127.0.0.1', dbname='postgres', autocommit=True) as admin:
            if not admin.execute('SELECT 1 FROM pg_timezone_names WHERE name = %s', (database_timezone,)).fetchone():
                raise SystemExit('TEST_DATABASE_TIMEZONE must name a PostgreSQL timezone')
            username = admin.execute('SELECT current_user').fetchone()[0]
            admin.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(database)))
            created_database = True
            admin.execute(sql.SQL('ALTER DATABASE {} SET timezone TO {}').format(
                sql.Identifier(database), sql.Literal(database_timezone)))
        urls = {}
        for service in SERVICES:
            listener = socket.socket()
            listener.bind(('127.0.0.1', 0))
            reservations[service] = listener
            urls[service] = 'http://127.0.0.1:' + str(listener.getsockname()[1])
        env = {
            **os.environ,
            'DATABASE_URL': URL.create('postgresql+psycopg', username=username,
                                      host='127.0.0.1', database=database).render_as_string(hide_password=False),
            'JWT_SECRET': secrets.token_urlsafe(48), 'SERVICE_SECRET': secrets.token_urlsafe(48),
            'INTEGRATION_TIMEOUT': '5',
            **{service.upper() + '_URL': url for service, url in urls.items()},
            'AUDIT_URL': urls['logs'] + '/Tamer-Lammam/logs',
            'NOTIFICATION_URL': urls['notifications'] + '/Joe-Dib/notifications',
            'VULNERABILITIES_PATH': '/Joe-Dib/vulnerabilities',
        }
        subprocess.run([sys.executable, '-m', 'alembic', 'upgrade', 'head'],
                       cwd=ROOT, env=env, check=True)
        # Configure this verifier's database helpers only after creating a new DB.
        os.environ.update(env)
        from sqlalchemy import func, select
        from shared.db import SessionLocal, engine
        from shared.models import Asset, Incident, OutboxEvent, Role, User
        from shared.security import passwords
        from services.audit_logging.models import AuditLog
        from services.notifications.models import Notification
        from services.vulnerabilities.models import Vulnerability
        from scripts.deliver_events import deliver

        password = secrets.token_urlsafe(24) + 'Aa1!'
        hashed = passwords.hash(password)
        ids = {}
        with SessionLocal() as db:
            for role, value in [('admin', Role.ADMIN), ('analyst', Role.ANALYST),
                                ('employee', Role.EMPLOYEE), ('auditor', Role.AUDITOR)]:
                user = User(full_name='Integration ' + role, username='integration_' + role,
                            email=role + '@example.com', password_hash=hashed,
                            department='Integration', role=value.value)
                db.add(user)
                db.flush()
                ids[role] = user.id
            db.commit()

        def start(service):
            module, _ = SERVICES[service]
            reservation = reservations.pop(service, None)
            if reservation is not None:
                reservation.close()
            log = (directory / (service + '.log')).open('ab')
            logs.append(log)
            process = subprocess.Popen([
                sys.executable, '-m', 'uvicorn', f'services.{module}.main:app',
                '--host', '127.0.0.1', '--port', urls[service].rsplit(':', 1)[1],
            ], cwd=ROOT, env=env, stdout=log, stderr=log)
            processes.append(process)
            running[service] = process

        for service in SERVICES:
            start(service)
        tokens = {}
        with httpx.Client(timeout=10) as client:
            def ready(service):
                deadline = time.monotonic() + 45
                while time.monotonic() < deadline:
                    if running[service].poll() is not None:
                        raise RuntimeError(service + ' exited; inspect its local log')
                    try:
                        response = client.get(urls[service] + SERVICES[service][1] + '/health')
                        if response.status_code == 200:
                            return
                    except httpx.HTTPError:
                        pass
                    time.sleep(0.1)
                raise RuntimeError(service + ' did not become ready')

            def request(service, method, route, *, role='admin', body=None,
                        expected=200, headers=None, label=None):
                auth = {'Authorization': 'Bearer ' + tokens[role]} if role else {}
                response = client.request(method, urls[service] + SERVICES[service][1] + route,
                                          json=body, headers={**auth, **(headers or {})})
                checks.append({'name': label or f'{service}: {method} {route}',
                               'status': response.status_code, 'expected': expected})
                if response.status_code != expected:
                    raise AssertionError(f'{service} {method} {route}: expected {expected}, got {response.status_code}')
                return response.json() if response.content else None

            def drain():
                for _ in range(10):
                    outcome = deliver()
                    if outcome['failed'] or outcome['unconfigured']:
                        raise AssertionError('Delivery failed: ' + str(outcome))
                    with SessionLocal() as db:
                        pending = db.scalar(select(func.count()).select_from(OutboxEvent).where(OutboxEvent.delivered_at.is_(None)))
                    if not pending:
                        return
                raise AssertionError('Delivery did not finish within ten batches')

            for service in SERVICES:
                ready(service)
                request(service, 'GET', '/health', role=None)
            protected = {'users': '/users', 'threats': '/threats', 'logs': '/logs',
                         'reports': '/reports/summary', 'notifications': '/notifications/search'}
            for service in SERVICES:
                request(service, 'GET', protected.get(service, '/' + service),
                        role=None, expected=401,
                        label=service + ': missing authentication is rejected and audited')
            with SessionLocal() as db:
                rejected = db.scalars(select(OutboxEvent).where(
                    OutboxEvent.target == 'audit')).all()
                sources = [event.source_service for event in rejected
                           if event.payload.get('action') == 'authentication_rejected']
                if sorted(sources) != sorted(SERVICES):
                    raise AssertionError('Each service must record one authentication rejection')
            for role in ids:
                token = request('users', 'POST', '/users/login', role=None,
                                body={'identifier': 'integration_' + role, 'password': password})
                tokens[role] = token['access_token']
            request('users', 'POST', '/users/login', role=None, expected=401,
                    body={'identifier': 'integration_employee', 'password': 'incorrect'})
            request('users', 'PUT', f'/users/{ids["analyst"]}/role', body={'role': 'Security Analyst'})
            request('assets', 'GET', '/assets', role='employee', expected=403)
            request('logs', 'GET', '/logs', role='analyst', expected=403)
            asset = request('assets', 'POST', '/assets', expected=201, body={
                'name': 'Integration server', 'asset_type': 'Server', 'ip_address': '192.0.2.90',
                'department': 'Integration', 'owner_id': ids['employee'], 'criticality': 'Critical',
            })
            fetched = request('assets', 'GET', f'/assets/{asset["id"]}')
            if fetched != asset:
                raise AssertionError('Asset create/read response changed')
            incident = request('incidents', 'POST', '/incidents', role='employee', expected=201, body={
                'title': 'Integration incident', 'description': 'Synthetic local check',
                'category': 'Unauthorized access', 'severity': 'High',
                'reporter_id': ids['employee'], 'asset_id': asset['id'],
            })
            iid = incident['id']
            request('incidents', 'PUT', f'/incidents/{iid}/assign', role='employee',
                    body={'analyst_id': ids['analyst']}, expected=403)
            request('incidents', 'PUT', f'/incidents/{iid}/assign', body={'analyst_id': ids['analyst']})
            request('assets', 'GET', f'/assets/{asset["id"]}', role='analyst')
            request('incidents', 'PUT', f'/incidents/{iid}/status', role='analyst',
                    body={'status': 'Closed'}, expected=409)
            request('incidents', 'POST', f'/incidents/{iid}/notes', role='analyst', expected=201,
                    body={'content': 'Real HTTP integration check with synthetic data.'})
            for status in ['Under Investigation', 'Mitigated', 'Resolved', 'Closed']:
                closed = request('incidents', 'PUT', f'/incidents/{iid}/status',
                                 role='analyst', body={'status': status})
            if not closed['resolved_at'].endswith('Z'):
                raise AssertionError('Incident resolution is not serialized in UTC')
            threat = request('threats', 'POST', '/threats', expected=201, body={
                'threat_type': 'Domain', 'threat_value': 'INTEGRATION.EXAMPLE.',
                'description': 'Synthetic integration indicator', 'severity': 'Critical', 'source': 'Local check',
            })
            fetched = request('threats', 'GET', f'/threats/{threat["id"]}')
            if threat != fetched or not fetched['date_added'].endswith('Z'):
                raise AssertionError('Threat timestamp changed after reload')
            vulnerability = request('vulnerabilities', 'POST', '/vulnerabilities', expected=201, body={
                'title': 'Synthetic integration finding', 'description': 'Local integration check',
                'cve_identifier': 'CVE-2026-10001', 'cvss_score': 9.5, 'severity': 'Critical',
                'asset_id': asset['id'], 'discovery_source': 'Local check',
            })
            for status in ['Under Investigation', 'In Progress', 'Resolved', 'Closed']:
                request('vulnerabilities', 'PUT', f'/vulnerabilities/{vulnerability["id"]}',
                        role='analyst', body={'status': status})
            playbook = request('playbooks', 'POST', '/playbooks', expected=201, body={
                'name': 'Integration playbook', 'description': 'Two synthetic response steps',
                'incident_category': 'Unauthorized access', 'severity': 'High',
            })
            actions = [request('playbooks', 'POST', f'/playbooks/{playbook["id"]}/actions',
                               expected=201, body={'description': f'Step {step}', 'step_number': step,
                                                   'assigned_user_id': ids['analyst']}) for step in [1, 2]]
            request('playbooks', 'PUT', f'/actions/{actions[1]["id"]}/status', role='analyst',
                    expected=409, body={'status': 'In Progress'})
            for action in actions:
                for status in ['In Progress', 'Completed']:
                    request('playbooks', 'PUT', f'/actions/{action["id"]}/status',
                            role='analyst', body={'status': status})
            detail = request('playbooks', 'GET', f'/playbooks/{playbook["id"]}', role='auditor')
            if detail['completed_actions'] != 2 or detail['completion_percent'] != 100:
                raise AssertionError('Playbook progress is incorrect')
            drain()
            notifications = request('notifications', 'GET', f'/notifications/user/{ids["analyst"]}', role='analyst')
            assignment = [n for n in notifications if n['notification_type'] == 'Incident Assignment']
            if len(assignment) != 1:
                raise AssertionError('Incident assignment did not deliver exactly one notification')
            nid = assignment[0]['id']
            first = request('notifications', 'PUT', f'/notifications/{nid}/read', role='analyst')
            second = request('notifications', 'PUT', f'/notifications/{nid}/read', role='analyst')
            if first != second or not first['read_at'].endswith('Z'):
                raise AssertionError('Repeated mark-read changed the notification timestamp')
            drain()
            with SessionLocal() as db:
                kinds = set(db.scalars(select(Notification.notification_type)).all())
                if kinds != {'Incident Assignment', 'Security Alert', 'System Notification', 'Threat Alert', 'Vulnerability Alert'}:
                    raise AssertionError('Not all five automatic notification types were delivered')
                retries = [(event.target, event.id, event.payload) for event in db.scalars(
                    select(OutboxEvent).where(OutboxEvent.delivered_at.is_not(None)).order_by(OutboxEvent.id)).all()]
            for target in ['audit', 'notification']:
                _, event_id, payload = next(event for event in retries if event[0] == target)
                service, route = ('logs', '/logs') if target == 'audit' else ('notifications', '/notifications')
                request(service, 'POST', route, role=None, expected=200, body=payload,
                        headers={'X-Service-Key': env['SERVICE_SECRET'], 'Idempotency-Key': f'joseph-{event_id}'},
                        label=target + ' delivery replay is idempotent')

            # Real network outage: preserve one pending event, then deliver it
            # successfully after restarting only this temporary notification API.
            running['notifications'].terminate()
            running['notifications'].wait(timeout=10)
            with SessionLocal() as db:
                event = OutboxEvent(target='notification', source_service='integration', payload={
                    'user_id': ids['admin'], 'title': 'Recovery check', 'message': 'Synthetic retry',
                    'notification_type': 'System Notification', 'severity': 'Low',
                })
                db.add(event)
                db.commit()
                retry_id = event.id
            failed = deliver()
            if failed['failed'] != 1:
                raise AssertionError('Unavailable notification service did not preserve a failed delivery')
            start('notifications')
            ready('notifications')
            drain()
            with SessionLocal() as db:
                event = db.get(OutboxEvent, retry_id)
                if event.attempts != 2 or event.delivered_at is None:
                    raise AssertionError('Delivery was not retried successfully after recovery')
            checks.append({'name': 'Notification outage preserves event and recovery delivers it once', 'passed': True})

            reports = {name: request('reports', 'GET', '/reports/' + name, role='auditor')
                       for name in ['summary', 'incidents', 'assets', 'threats', 'vulnerabilities', 'activity']}
            with SessionLocal() as db:
                counts = {name: db.scalar(select(func.count()).select_from(model)) for name, model in [
                    ('users', User), ('assets', Asset), ('incidents', Incident),
                    ('vulnerabilities', Vulnerability), ('logs', AuditLog),
                ]}
            for name, field in [('incidents', 'total_incidents'), ('assets', 'total_assets'),
                                ('vulnerabilities', 'total_vulnerabilities'), ('activity', 'total_activities')]:
                expected = counts['logs' if name == 'activity' else name]
                if reports[name][field] != expected:
                    raise AssertionError(name + ' report disagrees with PostgreSQL')
            if reports['summary']['users'] != counts['users'] or reports['threats']['total_threats'] != 1:
                raise AssertionError('Summary or threat report is incorrect')
            request('reports', 'GET', '/reports/summary', role='employee', expected=403)
            drain()
            running['users'].terminate()
            running['users'].wait(timeout=10)
            request('assets', 'GET', '/assets', expected=503,
                    label='Identity outage rejects protected operation with 503')
        from datetime import datetime, timezone
        report = {'result': 'passed', 'executed_at': datetime.now(timezone.utc).isoformat(),
                  'database_timezone': database_timezone, 'services': list(SERVICES),
                  'checks': checks, 'report_database_counts': counts,
                  'all_five_notification_types_delivered': True,
                  'notification_recovery_verified': True, 'identity_outage_rejected': True}
        report['authentication_denials_audited_in_all_nine_services'] = True
        target = ROOT / '_local' / 'team-integration-results.json'
        target.write_text(json.dumps(report, indent=2) + '\n')
        print(f'Passed {len(checks)} live checks across nine services. Safe summary: {target}', flush=True)
    finally:
        for listener in reservations.values():
            listener.close()
        for process in processes:
            if process.poll() is None:
                process.terminate()
        for process in processes:
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        for log in logs:
            log.close()
        if engine is not None:
            engine.dispose()
        if created_database:
            with psycopg.connect(host='127.0.0.1', dbname='postgres', autocommit=True) as admin:
                admin.execute(sql.SQL('DROP DATABASE {} WITH (FORCE)').format(sql.Identifier(database)))


if __name__ == '__main__':
    main()

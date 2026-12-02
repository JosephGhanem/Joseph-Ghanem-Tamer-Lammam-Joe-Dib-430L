"""Run Joe's Compose checks using only synthetic records and private test credentials."""
import argparse
import json
import os
from pathlib import Path
import subprocess
from time import sleep
from uuid import uuid4

import httpx

P = '/Joe-Dib'
PORTS = {'users': 8201, 'assets': 8202, 'vulnerabilities': 8207, 'notifications': 8208, 'playbooks': 8209}
SEED_ACCOUNTS = """
import json
import secrets
from shared.db import SessionLocal
from shared.models import Role, User
from shared.security import passwords
accounts = {}
roles = {'admin': Role.ADMIN, 'employee': Role.EMPLOYEE, 'other': Role.EMPLOYEE}
with SessionLocal.begin() as db:
    for label, role in roles.items():
        name = 'joe_' + secrets.token_hex(5)
        password = secrets.token_urlsafe(24) + 'Aa1!'
        user = User(username=name, full_name='Sprint II Fixture', email=name+'@example.com',
                    password_hash=passwords.hash(password), department='Lab', role=role.value)
        db.add(user)
        db.flush()
        accounts[label] = dict(identifier=name, password=password, id=user.id)
print(json.dumps(accounts))
"""
SEED_WORKFLOW = """
from datetime import timedelta
import sys
from services.notifications.models import Notification
from services.notifications.overdue import workflow_settings
from shared.db import SessionLocal
from shared.models import now
owner = int(sys.argv[1])
threshold = workflow_settings().joe_overdue_minutes
with SessionLocal.begin() as db:
    old = Notification(user_id=owner, title='Synthetic overdue alert', message='Lab fixture',
                       notification_type='Security Alert', severity='Critical',
                       created_at=now() - timedelta(minutes=threshold + 1))
    db.add_all([old, Notification(user_id=owner, title='Synthetic new alert', message='Lab fixture',
                                 notification_type='Security Alert', severity='Critical')])
    db.flush()
    print(old.id)
"""


def verify(env_path, account_path):
    compose = ['docker', 'compose', '--env-file', str(env_path), '-f', 'compose.sprint2-joe.yaml']

    def docker(*args, capture=False):
        return subprocess.run(compose + list(args), text=True, capture_output=capture, check=True)

    def call(service, method, path, expected=200, account=None, payload=None, label=None):
        response = client.request(method, f'http://127.0.0.1:{PORTS[service]}{path}',
                                  headers={'Authorization': 'Bearer '+tokens[account]} if account else None, json=payload)
        assert response.status_code == expected, (label, response.status_code, response.text)
        print(f'{label or service} | {method} {path} | {response.status_code}', flush=True)
        return response.json() if response.content else None

    def wait(service, path):
        for _ in range(40):
            try:
                if client.get(f'http://127.0.0.1:{PORTS[service]}{path}').status_code == 200:
                    return
            except httpx.HTTPError:
                pass
            sleep(.25)
        raise RuntimeError(f'{service} did not recover')

    if account_path.exists():
        accounts = json.loads(account_path.read_text())
    else:
        accounts = json.loads(docker('exec', '-T', 'vulnerabilities', 'python', '-c', SEED_ACCOUNTS, capture=True).stdout)
        fd = os.open(account_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'w') as out:
            json.dump(accounts, out)

    tokens = {}
    with httpx.Client(timeout=8) as client:
        for name in PORTS:
            wait(name, ('/Joseph-Ghanem' if name in ('users', 'assets') else P) + '/health')
        for label, account in accounts.items():
            response = client.post('http://127.0.0.1:8201/Joseph-Ghanem/users/login',
                                   json={key: account[key] for key in ('identifier', 'password')})
            response.raise_for_status()
            tokens[label] = response.json()['access_token']

        for service in ('vulnerabilities', 'notifications'):
            print(call(service, 'GET', P + '/ready', label='Healthy readiness'), flush=True)
        try:
            docker('stop', 'assets')
            print(call('vulnerabilities', 'GET', P + '/ready', 503, label='Asset outage readiness'), flush=True)
        finally:
            docker('start', 'assets')
            wait('assets', '/Joseph-Ghanem/health')

        try:
            docker('stop', 'users')
            for service in ('vulnerabilities', 'notifications'):
                print(call(service, 'GET', P + '/ready', 503, label=service + ' identity unavailable'), flush=True)
                call(service, 'GET', P + '/health', label=service + ' database still healthy')
        finally:
            docker('start', 'users')
            wait('users', '/Joseph-Ghanem/health')
        for service in ('vulnerabilities', 'notifications'):
            print(call(service, 'GET', P + '/ready', label=service + ' readiness restored'), flush=True)

        suffix = uuid4().hex[:6]
        asset = call('assets', 'POST', '/Joseph-Ghanem/assets', 201, 'admin',
                     {'name': 'Synthetic ' + suffix, 'asset_type': 'Server', 'ip_address': '192.0.2.10',
                      'department': 'Lab', 'owner_id': accounts['employee']['id'], 'criticality': 'High'})
        item = call('vulnerabilities', 'POST', P + '/vulnerabilities', 201, 'admin',
                    {'title': 'Synthetic record ' + suffix, 'description': 'Course fixture',
                     'asset_id': asset['id'], 'cve_identifier': 'CVE-2026-10001', 'cvss_score': 9.1,
                     'severity': 'Critical', 'discovery_source': 'Lab'})
        raw = docker('exec', '-T', 'notifications', 'python', '-c', SEED_WORKFLOW,
                     str(accounts['employee']['id']), capture=True).stdout
        source_id = int(raw)
        print(f'Synthetic overdue alert {source_id} and a fresh alert seeded for the same recipient', flush=True)
        scan = P + '/notifications/workflow-alerts/scan'
        call('notifications', 'POST', scan, 403, 'employee', label='Scan denied to regular user')
        first = call('notifications', 'POST', scan, account='admin', label='First overdue scan')
        second = call('notifications', 'POST', scan, account='admin', label='Repeat overdue scan')
        print(f'First scan {first}. Repeat scan {second}.', flush=True)
        assert first['created'] == 1 and second['created'] == 0
        inbox = call('notifications', 'GET', P + f'/notifications/user/{accounts["employee"]["id"]}', account='employee')
        reminder = next(row for row in inbox if f'#{source_id} ' in row['message'])
        notify_path = P + f'/notifications/{reminder["id"]}'
        call('notifications', 'GET', notify_path, 403, 'other', label='Reminder denied to another user')
        call('notifications', 'GET', notify_path, account='employee', label='Reminder visible to its owner')

        category = 'Synthetic exercise ' + suffix
        play = call('playbooks', 'POST', P + '/playbooks', 201, 'admin',
                    {'name': 'Review exercise', 'description': 'Review indicators and document findings',
                     'incident_category': category, 'severity': 'High'})
        recommend = P + '/playbooks/recommendations'
        matching = call('playbooks', 'GET', recommend + f'?category={category}&severity=High', account='admin')
        no_match = call('playbooks', 'GET', recommend + f'?category={category}&severity=Low', account='admin')
        assert [item['id'] for item in matching] == [play['id']] and not no_match
        print(f'Matching recommendation: {matching[0]["name"]} (#{play["id"]}). Other severity: {no_match}.', flush=True)

        docker('restart', 'postgres', 'vulnerabilities', 'notifications', 'playbooks')
        for service, path, account in (
            ('vulnerabilities', P + f'/vulnerabilities/{item["id"]}', 'admin'),
            ('notifications', notify_path, 'employee'),
            ('playbooks', P + f'/playbooks/{play["id"]}', 'admin'),
        ):
            wait(service, P + '/health')
            call(service, 'GET', path, account=account, label=service + ' record persisted after restart')
        print('All three records persisted after database and service restarts', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--env-file', required=True, type=Path)
    parser.add_argument('--accounts', required=True, type=Path)
    args = parser.parse_args()
    verify(args.env_file, args.accounts)


if __name__ == '__main__':
    main()

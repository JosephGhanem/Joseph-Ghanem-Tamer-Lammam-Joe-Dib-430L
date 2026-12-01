"""Exercise the isolated Sprint II Compose stack and write a private Postman environment."""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
from statistics import median
import subprocess
from time import sleep
from uuid import uuid4

import httpx
from dotenv import dotenv_values

PREFIX = '/Tamer-Lammam'
SEED = """
import json
import secrets
from shared.db import SessionLocal
from shared.models import Role, User
from shared.security import passwords

accounts = {}
with SessionLocal.begin() as db:
    for role in (Role.ADMIN, Role.EMPLOYEE):
        name = 'sprint2_' + secrets.token_hex(5)
        password = secrets.token_urlsafe(24) + 'Aa1!'
        db.add(User(username=name, full_name='Sprint II Demo', email=name + '@example.com',
                    password_hash=passwords.hash(password), department='Demo', role=role.value))
        accounts[role.name.lower()] = dict(identifier=name, password=password)
print(json.dumps(accounts))
"""


def run(env_file, postman_env):
    compose = ['docker', 'compose', '--env-file', str(env_file), '-f', 'compose.sprint2-tamer.yaml']
    config = dotenv_values(env_file)
    ttl = int(config.get('REPORT_CACHE_TTL', 30))
    threshold = int(config.get('REPORT_BREAKER_FAILURES', 3))
    cooldown = int(config.get('REPORT_BREAKER_COOLDOWN', 10))
    if ttl <= 0:
        raise ValueError('Set a positive REPORT_CACHE_TTL to verify caching')

    def docker(*args, capture=False):
        return subprocess.run([*compose, *args], check=True, text=True, capture_output=capture)

    hosts = {name: 'http://127.0.0.1:' + str(config.get(f'TAMER_{name.upper()}_PORT', port))
             for name, port in [('users', 8001), ('threats', 8004), ('audit', 8005), ('reports', 8006)]}
    with httpx.Client(timeout=8) as client:
        def get(service, endpoint, **kwargs):
            return client.get(hosts[service] + PREFIX + endpoint, **kwargs)

        def check(response, code, label):
            assert response.status_code == code, (label, response.status_code, response.text)
            print(f'{label} | {response.request.method} {response.request.url.path} | '
                  f'{response.status_code} | {response.elapsed.total_seconds()*1000:.2f} ms',
                  flush=True)
            return response

        def health(service):
            for _ in range(30):
                try:
                    if get(service, '/health').status_code == 200:
                        return
                except httpx.TransportError:
                    pass
                sleep(0.3)
            raise RuntimeError(f'{service} did not become healthy')

        docker('ps', '-a')
        docker('images', 'threats', 'audit', 'reports')
        for service in ('threats', 'audit', 'reports'):
            health(service)
            check(get(service, '/health'), 200, f'{service} healthy')
        if postman_env.exists():
            accounts = json.loads(postman_env.read_text())['accounts']
        else:
            accounts = json.loads(docker('exec', '-T', 'reports', 'python', '-c', SEED, capture=True).stdout)
        values = [{'key': f'{role}_{key}', 'value': value, 'enabled': True, 'type': 'secret'}
                  for role, account in accounts.items() for key, value in account.items()]
        values += [{'key': f'{service}_base', 'value': f'http://{service}:{port}', 'enabled': True}
                   for service, port in [('users',8001), ('threats',8004), ('audit',8005), ('reports',8006)]]
        if not postman_env.exists():
            with os.fdopen(os.open(postman_env, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w') as handle:
                json.dump(dict(name='Tamer Sprint II private environment', values=values, accounts=accounts), handle)

        login = client.post(hosts['users'] + '/Joseph-Ghanem/users/login', json=accounts['admin'])
        login.raise_for_status()
        headers = {'Authorization': 'Bearer ' + login.json()['access_token']}
        threat_data = dict(threat_type='Domain', threat_value='sprint2-' + uuid4().hex[:12] + '.example',
                           severity='High', source='Sprint II demonstration', description='Synthetic test indicator')
        report_path = '/reports/threats'
        threat = check(client.post(hosts['threats'] + PREFIX + '/threats', headers=headers, json=threat_data),
                       201, 'Create synthetic indicator').json()
        indicator = '/threats/' + str(threat['id'])

        def cached(expected, reason=''):
            label = f'Cache {expected}' + (f' {reason}' if reason else '')
            response = check(get('reports', report_path, headers=headers), 200, label)
            assert response.headers.get('X-Report-Cache') == expected
            return response

        cached('MISS', 'on first request')
        cached('HIT', 'on repeat request')
        sleep(ttl + 0.2)
        cached('MISS', 'after TTL expired')
        check(client.put(hosts['threats'] + PREFIX + indicator, headers=headers, json={'severity': 'Critical'}),
              200, 'Update indicator severity')
        assert cached('MISS', 'after committed update').json()['by_severity']['Critical'] >= 1
        current = datetime.now(timezone.utc).date()
        dates = {'start': current.isoformat(), 'end': (current + timedelta(days=1)).isoformat()}
        direct = check(get('threats', '/threats/analytics/severity-trend', headers=headers, params=dates),
                       200, 'PostgreSQL severity trend').json()
        aggregate = check(get('reports', '/reports/analytics/threat-severity-trend', headers=headers, params=dates),
                          200, 'Report severity trend over internal network').json()
        assert direct == aggregate and aggregate['total'] >= 1
        print(f'Analytics response: {json.dumps(aggregate)}', flush=True)

        # Restart reports before each pair to compare the same request cold and warm.
        cold, warm = [], []
        for _ in range(5):
            docker('restart', 'reports')
            health('reports')
            cold.append(cached('MISS').elapsed.total_seconds()*1000)
            warm.append(cached('HIT').elapsed.total_seconds()*1000)
        print(f'Cache latency | five paired requests | median cold {median(cold):.2f} ms | median warm {median(warm):.2f} ms',
              flush=True)

        breaker_path = '/reports/analytics/threat-severity-trend'
        check(get('reports', breaker_path, headers=headers, params=dates), 200, 'Circuit closed')
        try:
            docker('pause', 'threats')
            for index in range(threshold):
                label = f'Source timeout {index + 1}'
                response = check(get('reports', breaker_path, headers=headers, params=dates), 503, label)
                assert response.json()['message'] == 'Threats report source could not be reached'
                print(f'  {response.json()}', flush=True)
            response = check(get('reports', breaker_path, headers=headers, params=dates), 503, 'Circuit open')
            assert response.headers['Retry-After'] == str(cooldown)
        finally:
            docker('unpause', 'threats')
            health('threats')
        sleep(cooldown + 0.2)
        check(get('reports', breaker_path, headers=headers, params=dates), 200, 'Half-open probe and recovery')
        check(get('reports', breaker_path, headers=headers, params=dates), 200, 'Circuit closed after recovery')
        transitions = docker('logs', '--tail', '30', 'reports', capture=True)
        for line in (transitions.stdout + transitions.stderr).splitlines():
            if 'Report source circuit ' in line:
                print(line, flush=True)
        docker('restart', 'threats', 'audit', 'postgres')
        for service in ('threats', 'audit', 'reports'):
            health(service)
            check(get(service, '/health'), 200, f'{service} healthy after restarts')
        preserved = check(get('threats', indicator, headers=headers), 200, 'Indicator persists after PostgreSQL restart')
        assert preserved.json()['severity'] == 'Critical'
        docker('logs', '--tail', '15', 'threats', 'audit', 'reports')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--env-file', required=True, type=Path)
    parser.add_argument('--postman-env', required=True, type=Path)
    args = parser.parse_args()
    run(args.env_file, args.postman_env)

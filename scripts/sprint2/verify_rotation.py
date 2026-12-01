"""Rotate the local Compose JWT key and verify old and new token behavior."""
from pathlib import Path
from secrets import token_hex, token_urlsafe
import subprocess
from time import sleep

import httpx

ROOT = Path(__file__).resolve().parents[2]
PREFIX = 'http://127.0.0.1:8001/Joseph-Ghanem'
CREDENTIAL = ROOT / '_local/sprint2-secrets' / 'jwt_secret'
COMPOSE = ['docker', 'compose', '-f', str(ROOT / 'compose.sprint2.yaml')]


def refresh_containers():
    subprocess.run([*COMPOSE, 'up', '-d', '--force-recreate', 'users', 'assets', 'incidents'],
                   cwd=ROOT, check=True)
    for _ in range(30):
        try:
            if all(httpx.get(f'http://127.0.0.1:{port}/Joseph-Ghanem/health').is_success
                   for port in (8001, 8002, 8003)):
                return
        except httpx.TransportError:
            pass
        sleep(1)
    raise RuntimeError('Timed out waiting for all three services')


def replace_key(value):
    replacement = CREDENTIAL.with_name('jwt_secret.next')
    with replacement.open('x') as target:
        target.write(value)
    replacement.chmod(0o444)
    replacement.replace(CREDENTIAL)


def main():
    username = 'rotation_' + token_hex(6)
    password = 'Aa9!' + token_urlsafe(24)
    profile = f'{PREFIX}/users/{username}'
    with httpx.Client(timeout=8) as client:
        client.post(f'{PREFIX}/users/register', json={
            'username': username, 'password': password,
            'email': username + '@example.com', 'full_name': 'Rotation tester', 'department': 'Lab',
        }).raise_for_status()

        def token():
            login = client.post(f'{PREFIX}/users/login', json={'identifier': username, 'password': password})
            login.raise_for_status()
            return login.json()['access_token']

        def verify(label, bearer, expected):
            headers = {'Authorization': f'Bearer {bearer}'}
            for url in (profile, 'http://127.0.0.1:8003/Joseph-Ghanem/incidents'):
                response = client.get(url, headers=headers)
                print(f'{label} | GET {url.split("/Joseph-Ghanem")[1]} | HTTP {response.status_code}', flush=True)
                assert response.status_code == expected

        old_token = token()
        verify('Before rotation using original token', old_token, 200)
        previous = CREDENTIAL.read_text()
        replace_key(token_urlsafe(48) + '\n')
        print('Replaced the local mounted JWT signing key', flush=True)
        try:
            refresh_containers()
            verify('After rotation using original token', old_token, 401)
            verify('After rotation using newly issued token', token(), 200)
        except BaseException:
            replace_key(previous)
            refresh_containers()
            raise
        print('JWT replacement verified. Signing keys and tokens were omitted.', flush=True)


if __name__ == '__main__':
    main()

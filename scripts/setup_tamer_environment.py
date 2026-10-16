"""Generate private configuration for an isolated Docker learning database."""
import os
import secrets
from pathlib import Path

from sqlalchemy import URL

ROOT = Path(__file__).resolve().parents[1]


def main():
    env_file = ROOT / '.env'
    if env_file.exists():
        raise SystemExit('Existing .env preserved. Review its settings before using compose.tamer.yaml.')
    user, database, port = 'tamer_435_dev', 'tamer_435_sprint1', 55435
    password = secrets.token_urlsafe(32)
    url = URL.create('postgresql+psycopg', username=user, password=password,
                     host='127.0.0.1', port=port, database=database)
    values = {
        'DATABASE_URL': url.render_as_string(hide_password=False),
        'JWT_SECRET': secrets.token_urlsafe(48),
        'SERVICE_SECRET': secrets.token_urlsafe(48),
        'TAMER_POSTGRES_USER': user,
        'TAMER_POSTGRES_DB': database,
        'TAMER_POSTGRES_PORT': str(port),
        'TAMER_POSTGRES_PASSWORD': password,
        'AUDIT_URL': 'http://127.0.0.1:8005/Tamer-Lammam/logs',
        'NOTIFICATION_URL': 'http://127.0.0.1:8008/Joe-Dib/notifications',
        'VULNERABILITIES_URL': 'http://127.0.0.1:8007',
        'VULNERABILITIES_PATH': '/Joe-Dib/vulnerabilities',
    }
    descriptor = os.open(env_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, 'w') as handle:
        handle.write(''.join(f'{key}={value}\n' for key, value in values.items()))
    print('Created ignored .env with private credentials for the isolated Tamer database on port 55435.')
    print('Next: docker compose -f compose.tamer.yaml up -d --wait')


if __name__ == '__main__':
    main()

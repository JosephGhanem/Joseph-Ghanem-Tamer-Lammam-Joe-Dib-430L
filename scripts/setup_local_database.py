"""Create an isolated development database; never modify an existing role/database."""
import os
import secrets
from pathlib import Path

import psycopg
from psycopg import sql
from sqlalchemy import URL

ROLE = 'joseph_435_dev'
DATABASE = 'joseph_435_sprint1'


def main():
    env_file = Path(__file__).resolve().parents[1] / '.env'
    if env_file.exists():
        raise SystemExit('Existing .env found. Keep it; verify the configured connection instead.')
    password = secrets.token_urlsafe(32)
    # Uses the current macOS account for the initial local database connection.
    with psycopg.connect(host='127.0.0.1', dbname='postgres', autocommit=True) as admin:
        role_exists = admin.execute('SELECT 1 FROM pg_roles WHERE rolname = %s', (ROLE,)).fetchone()
        db_exists = admin.execute('SELECT 1 FROM pg_database WHERE datname = %s', (DATABASE,)).fetchone()
        if role_exists or db_exists:
            raise SystemExit('Project role/database already exists. No existing records were changed.')
        admin.execute(sql.SQL('CREATE ROLE {} LOGIN PASSWORD {} NOSUPERUSER NOCREATEDB NOCREATEROLE').format(sql.Identifier(ROLE), sql.Literal(password)))
        admin.execute(sql.SQL('CREATE DATABASE {} OWNER {}').format(sql.Identifier(DATABASE), sql.Identifier(ROLE)))
    url = URL.create('postgresql+psycopg', username=ROLE, password=password, host='127.0.0.1', port=5432, database=DATABASE)
    content = (
        f'DATABASE_URL={url.render_as_string(hide_password=False)}\n'
        f'JWT_SECRET={secrets.token_urlsafe(48)}\n'
        f'SERVICE_SECRET={secrets.token_urlsafe(48)}\n'
        'AUDIT_URL=http://127.0.0.1:8005/Tamer-Lammam/logs\n'
        'NOTIFICATION_URL=http://127.0.0.1:8008/Joe-Dib/notifications\n'
    )
    fd = os.open(env_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as handle:
        handle.write(content)
    with psycopg.connect(host='127.0.0.1', dbname=DATABASE, user=ROLE, password=password) as connection:
        assert connection.execute('SELECT current_database(), current_user').fetchone() == (DATABASE, ROLE)
    print('Created isolated project database and role; verified connection. Secrets saved only in ignored .env.')


if __name__ == '__main__':
    main()

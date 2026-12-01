"""Run tests in a disposable PostgreSQL database, never in the development DB."""
import os
import secrets
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

import psycopg
from psycopg import sql
from sqlalchemy import URL


def main():
    name = 'joseph_435_test_' + uuid4().hex[:12]
    database_port = int(os.environ.get('PGPORT', '5432'))
    database_timezone = os.environ.get('TEST_DATABASE_TIMEZONE', 'Asia/Beirut')
    root = Path(__file__).resolve().parents[1]
    with psycopg.connect(host='127.0.0.1', dbname='postgres', autocommit=True) as admin:
        if not admin.execute('SELECT 1 FROM pg_timezone_names WHERE name = %s', (database_timezone,)).fetchone():
            raise SystemExit('TEST_DATABASE_TIMEZONE must name a PostgreSQL timezone')
        admin.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(name)))
        user = admin.execute('SELECT current_user').fetchone()[0]
    env = {**os.environ, 'DATABASE_URL': URL.create('postgresql+psycopg', username=user, host='127.0.0.1', port=database_port, database=name).render_as_string(hide_password=False), 'JWT_SECRET': secrets.token_urlsafe(48), 'SERVICE_SECRET': secrets.token_urlsafe(48), 'TEST_DATABASE': name}
    result = 1
    try:
        # Change this disposable database only. This reproduces the non-UTC
        # defaults that previously made create/read/retry responses disagree.
        with psycopg.connect(host='127.0.0.1', dbname='postgres', autocommit=True) as admin:
            admin.execute(sql.SQL('ALTER DATABASE {} SET timezone TO {}').format(
                sql.Identifier(name), sql.Literal(database_timezone)))
        print(f'Testing against database timezone: {database_timezone}', flush=True)
        subprocess.run([sys.executable, '-m', 'alembic', 'upgrade', 'head'], cwd=root, env=env, check=True)
        subprocess.run([sys.executable, '-m', 'alembic', 'check'], cwd=root, env=env, check=True)
        result = subprocess.run([sys.executable, '-m', 'pytest', '-q', *sys.argv[1:]], cwd=root, env=env).returncode
        # Exercise downgrade/re-upgrade on this disposable database only.
        subprocess.run([sys.executable, '-m', 'alembic', 'downgrade', 'base'], cwd=root, env=env, check=True)
        subprocess.run([sys.executable, '-m', 'alembic', 'upgrade', 'head'], cwd=root, env=env, check=True)
    finally:
        with psycopg.connect(host='127.0.0.1', dbname='postgres', autocommit=True) as admin:
            admin.execute(sql.SQL('DROP DATABASE {} WITH (FORCE)').format(sql.Identifier(name)))
    raise SystemExit(result)


if __name__ == '__main__':
    main()

"""Run nine localhost APIs against a disposable database for evidence capture.

The private connection/credential file stays in ignored _local. Remove the
ready file or press Ctrl-C to stop; the processes and database are cleaned up.
"""
import json
import os
import secrets
import signal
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

from scripts.check_team_integration import SERVICES

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / '_local' / 'sprint1-session.json'


def main():
    directory = ROOT / '_local' / ('sprint1-evidence-' + uuid4().hex[:8])
    directory.mkdir(parents=True, mode=0o700)
    database = 'joseph_435_evidence_' + uuid4().hex[:12]
    processes, files, reservations = [], [], {}
    created = False
    engine = None
    def interrupted(*_):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, interrupted)
    try:
        with psycopg.connect(host='127.0.0.1', dbname='postgres', autocommit=True) as admin:
            username = admin.execute('SELECT current_user').fetchone()[0]
            admin.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(database)))
            created = True
            admin.execute(sql.SQL('ALTER DATABASE {} SET timezone TO {}').format(
                sql.Identifier(database), sql.Literal('Asia/Beirut')))
        urls = {}
        for service in SERVICES:
            listener = socket.socket()
            listener.bind(('127.0.0.1', 0))
            reservations[service] = listener
            urls[service] = 'http://127.0.0.1:' + str(listener.getsockname()[1])
        env = {**os.environ,
               'DATABASE_URL': URL.create('postgresql+psycopg', username=username,
                   host='127.0.0.1', database=database).render_as_string(hide_password=False),
               'JWT_SECRET': secrets.token_urlsafe(48), 'SERVICE_SECRET': secrets.token_urlsafe(48),
               **{name.upper() + '_URL': url for name, url in urls.items()},
               'AUDIT_URL': urls['logs'] + '/Tamer-Lammam/logs',
               'NOTIFICATION_URL': urls['notifications'] + '/Joe-Dib/notifications',
               'VULNERABILITIES_PATH': '/Joe-Dib/vulnerabilities'}
        subprocess.run([sys.executable, '-m', 'alembic', 'upgrade', 'head'],
                       cwd=ROOT, env=env, check=True)
        os.environ.update(env)
        from shared.db import SessionLocal, engine
        from shared.models import Role, User
        from shared.security import passwords
        accounts = {}
        with SessionLocal() as db:
            for key, role in [('admin', Role.ADMIN), ('analyst', Role.ANALYST),
                              ('employee', Role.EMPLOYEE), ('auditor', Role.AUDITOR)]:
                password = secrets.token_urlsafe(24) + 'Aa1!'
                user = User(full_name='Evidence ' + key.title(), username='evidence_' + key,
                            email=key + '@example.com', department='Synthetic Evidence',
                            role=role.value, password_hash=passwords.hash(password))
                db.add(user)
                db.flush()
                accounts[key] = {'username': user.username, 'password': password, 'id': user.id}
            db.commit()
        for service, (module, _) in SERVICES.items():
            reservations.pop(service).close()
            log = (directory / (service + '.log')).open('ab')
            files.append(log)
            processes.append(subprocess.Popen([sys.executable, '-m', 'uvicorn',
                'services.' + module + '.main:app', '--host', '127.0.0.1',
                '--port', urls[service].rsplit(':', 1)[1]], cwd=ROOT, env=env,
                stdout=log, stderr=log))
        with httpx.Client(timeout=5) as client:
            deadline = time.monotonic() + 45
            for service, (_, prefix) in SERVICES.items():
                while True:
                    try:
                        if client.get(urls[service] + prefix + '/health').status_code == 200:
                            break
                    except httpx.HTTPError:
                        pass
                    if time.monotonic() > deadline or any(p.poll() is not None for p in processes):
                        raise RuntimeError('Evidence services failed to start; inspect private logs')
                    time.sleep(.2)
        worker_log = (directory / 'worker.log').open('ab')
        files.append(worker_log)
        processes.append(subprocess.Popen([sys.executable, '-m', 'scripts.tamer_audit_worker'],
                         cwd=ROOT, env=env, stdout=worker_log, stderr=worker_log))
        PRIVATE.write_text(json.dumps({'env': env, 'urls': urls, 'accounts': accounts,
                                      'database': database}, indent=2) + '\n')
        PRIVATE.chmod(0o600)
        print('Evidence session ready; private credentials are in ignored _local/sprint1-session.json', flush=True)
        while PRIVATE.exists():
            if any(p.poll() is not None for p in processes):
                raise RuntimeError('Evidence service exited')
            time.sleep(.5)
    except KeyboardInterrupt:
        pass
    finally:
        PRIVATE.unlink(missing_ok=True)
        for reservation in reservations.values():
            reservation.close()
        for process in processes:
            if process.poll() is None:
                process.terminate()
        for process in processes:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        for handle in files:
            handle.close()
        if engine is not None:
            engine.dispose()
        if created:
            with psycopg.connect(host='127.0.0.1', dbname='postgres', autocommit=True) as admin:
                admin.execute(sql.SQL('DROP DATABASE {} WITH (FORCE)').format(sql.Identifier(database)))


if __name__ == '__main__':
    main()

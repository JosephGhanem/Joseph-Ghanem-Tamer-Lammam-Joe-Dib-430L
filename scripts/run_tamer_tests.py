"""Use Joseph's disposable-database runner against Tamer's local Docker server."""
import os
import subprocess
import sys
from pathlib import Path

from sqlalchemy.engine import make_url
from shared.config import settings


def main():
    url=make_url(settings().database_url)
    if url.host not in ('127.0.0.1','localhost'):
        raise SystemExit('This runner requires the isolated local PostgreSQL development setup.')
    env={**os.environ,'PGUSER':url.username or '', 'PGPASSWORD':url.password or '',
         'PGPORT':str(url.port or 5432),'PGHOST':'127.0.0.1'}
    result=subprocess.run([sys.executable,'-m','scripts.run_tests',*sys.argv[1:]],
                          cwd=Path(__file__).resolve().parents[1],env=env)
    raise SystemExit(result.returncode)


if __name__=='__main__':
    main()

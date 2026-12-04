"""Run identical Sprint I and Sprint II service workloads against disposable data."""
import argparse
import cProfile
import os
import pstats
import statistics
from pathlib import Path
from time import perf_counter

from line_profiler import LineProfiler
from memory_profiler import LineProfiler as MemoryProfiler, show_results
from sqlalchemy import text

from services.audit_logging.main import by_user
from services.security_reports.main import recent
from services.threat_intelligence.main import search
from services.threat_intelligence.schemas import ThreatView
from shared.db import SessionLocal
from shared.models import Criticality


def require_profile_database():
    from sqlalchemy.engine import make_url
    from shared.config import settings

    database = make_url(settings().database_url).database
    if not database or not database.startswith('tamer_sprint2_profile_'):
        raise SystemExit('Use a disposable PostgreSQL database named tamer_sprint2_profile_*')


def seed():
    with SessionLocal.begin() as db:
        db.execute(text("""
            INSERT INTO threats (threat_type, threat_value, description, severity, source, date_added)
            SELECT 'Domain', 'seed-' || n || '.example', 'Synthetic workload',
                   CASE WHEN n % 100 = 0 THEN 'Critical' ELSE 'Low' END, 'Profile',
                   '2026-12-01 00:00:00+00'::timestamptz + n * interval '1 second'
            FROM generate_series(1, 60000) AS n
        """))
        db.execute(text("""
            INSERT INTO logs (original_user_id, action, description, severity, related_service, timestamp)
            SELECT n % 100 + 1, 'profile', 'Synthetic workload', 'Information', 'users',
                   '2026-12-01 00:00:00+00'::timestamptz + n * interval '1 second'
            FROM generate_series(1, 60000) AS n
        """))
        db.execute(text('ANALYZE threats'))
        db.execute(text('ANALYZE logs'))


def run(output):
    with SessionLocal() as db, output.open('w') as log:
        rows = [dict(row) for row in db.execute(text(
            'SELECT id, threat_type, threat_value, description, severity, source, date_added '
            'FROM threats ORDER BY id LIMIT 15000')).mappings()]
        query = """
            EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM threats
            WHERE severity = 'Critical' ORDER BY id LIMIT 50
        """
        print('Threat search execution plan', file=log)
        for row in db.execute(text(query)):
            print(row[0], file=log)
        workloads = [
            ('Threat Intelligence', search, dict(threat_type=None, threat_value=None,
                                                 severity=Criticality.CRITICAL, source=None,
                                                 limit=50, offset=0, actor=None, db=db), 40),
            ('Audit Logging', by_user, dict(user_id=17, limit=50, offset=0, actor=None, db=db), 40),
            ('Security Reports', recent, dict(rows=rows, schema=ThreatView, field='date_added'), 6),
        ]
        for label, function, kwargs, iterations in workloads:
            print(f'\n{label} / {function.__name__} / {iterations} calls', file=log)
            expected = [item.id for item in function(**kwargs)]
            timings = []
            for _ in range(iterations):
                start = perf_counter()
                result = function(**kwargs)
                timings.append(perf_counter() - start)
                assert [item.id for item in result] == expected
            print(f'Median wall time: {statistics.median(timings) * 1000:.3f} ms', file=log)
            print(f'Returned {len(expected)} records, IDs {expected}', file=log)
            cpu = cProfile.Profile()
            for _ in range(iterations):
                cpu.runcall(function, **kwargs)
            pstats.Stats(cpu, stream=log).strip_dirs().sort_stats('cumulative').print_stats(12)
            line = LineProfiler()
            lined = line(function)
            for _ in range(iterations):
                lined(**kwargs)
            line.print_stats(stream=log)
            memory = MemoryProfiler()
            memory(function)(**kwargs)
            show_results(memory, stream=log)
        report = os.environ.get('PROFILE_VARIANT', 'unspecified')
        print(f'Completed {report} workload, wrote {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', action='store_true')
    parser.add_argument('--output', type=Path, default=Path('profile.txt'))
    args = parser.parse_args()
    require_profile_database()
    if args.seed:
        seed()
    else:
        run(args.output)

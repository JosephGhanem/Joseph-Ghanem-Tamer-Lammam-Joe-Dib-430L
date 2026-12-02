"""Profile three representative queries against an isolated synthetic database."""
import argparse
import cProfile
from pathlib import Path
import pstats
import statistics
from time import perf_counter

from line_profiler import LineProfiler
from memory_profiler import LineProfiler as MemoryProfiler, show_results
from sqlalchemy import text
from sqlalchemy.engine import make_url

from services.notifications.main import search as notification_search
from services.playbooks.main import retrieve
from services.vulnerabilities.main import search as vulnerability_search
from shared.config import settings
from shared.db import SessionLocal
from shared.models import Asset, Criticality, Role, User


def seed():
    with SessionLocal.begin() as db:
        db.add_all(User(username=f'profile{n}', full_name='Synthetic profile data',
                        email=f'profile{n}@example.test', password_hash='unused', department='Lab') for n in range(100))
        db.flush()
        db.add(Asset(name='Synthetic test server', asset_type='Server', ip_address='192.0.2.1',
                     owner_id=1, department='Lab', criticality='High'))
        db.flush()
        for statement in (
            """INSERT INTO vulnerabilities (title,description,cve_identifier,cvss_score,severity,asset_id,discovery_source,status,created_at)
               SELECT 'Fixture','Fixture','CVE-2026-' || n,7.1,
                      CASE WHEN n % 100 = 0 THEN 'Critical' ELSE 'Low' END,1,'Fixture','Open',now()
               FROM generate_series(1,30000) AS n""",
            """INSERT INTO notifications (title,message,user_id,notification_type,severity,status,created_at)
               SELECT 'Fixture','Fixture',(n % 100) + 1,'Security Alert','High','Unread',now()
               FROM generate_series(1,30000) AS n""",
            """INSERT INTO playbooks (name,description,incident_category,severity,created_by,created_at)
               SELECT 'Fixture','Fixture','Malware','High',1,now() FROM generate_series(1,100)""",
            """INSERT INTO response_actions (playbook_id,description,step_number,status)
               SELECT p,'Fixture',n,'Pending' FROM generate_series(1,100) p, generate_series(1,75) n""",
            """INSERT INTO action_history (action_id,playbook_id,status,description,step_number,changed_at)
               SELECT id,playbook_id,'Pending','Fixture',step_number,now()
               FROM response_actions CROSS JOIN generate_series(1,6)""",
            'ANALYZE vulnerabilities', 'ANALYZE notifications', 'ANALYZE action_history',
        ):
            db.execute(text(statement))


def profile(function, kwargs, output):
    function(**kwargs)
    elapsed = []
    cpu = cProfile.Profile()
    line = LineProfiler()
    timed = line(function)
    for _ in range(20):
        start = perf_counter()
        function(**kwargs)
        elapsed.append((perf_counter() - start) * 1000)
    for _ in range(10):
        cpu.runcall(function, **kwargs)
        timed(**kwargs)
    print(f'Median wall time: {statistics.median(elapsed):.3f} ms', file=output)
    pstats.Stats(cpu, stream=output).sort_stats('cumulative').print_stats(12)
    line.print_stats(stream=output)
    mem = MemoryProfiler()
    mem(function)(**kwargs)
    show_results(mem, stream=output)


def measure(destination):
    with SessionLocal() as db, destination.open('w') as output:
        cases = [
            ('Vulnerabilities', vulnerability_search,
             dict(cve_identifier=None, severity=Criticality.CRITICAL, asset_id=None, status=None, limit=50, offset=0),
             "SELECT * FROM vulnerabilities WHERE severity='Critical' ORDER BY id LIMIT 50"),
            ('Notifications', notification_search,
             dict(user_id=22, notification_type=None, severity=None, status=None, limit=50, offset=0),
             'SELECT * FROM notifications WHERE user_id=22 ORDER BY id LIMIT 50'),
            ('Playbooks', retrieve, {'playbook_id': 22},
             'SELECT * FROM action_history WHERE playbook_id=22 ORDER BY id'),
        ]
        for name, function, arguments, query in cases:
            print(f'\n{name} / {function.__name__}', file=output)
            profile(function, dict(arguments, actor={'role': Role.ADMIN}, db=db), output)
            for row in db.execute(text('EXPLAIN (ANALYZE, BUFFERS) ' + query)):
                print(row[0], file=output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if not (make_url(settings().database_url).database or '').startswith('joe_sprint2_profile_'):
        parser.error('Use an isolated joe_sprint2_profile_* database')
    if args.seed:
        seed()
    else:
        if not args.output:
            parser.error('--output is required for measurements')
        measure(args.output)


if __name__ == '__main__':
    main()

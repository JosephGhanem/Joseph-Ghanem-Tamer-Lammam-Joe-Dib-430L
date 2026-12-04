"""Run only against an empty, dedicated Sprint II profiling database."""
import argparse
import cProfile
from pathlib import Path
import pstats
from statistics import median
from time import perf_counter

from line_profiler import LineProfiler
from memory_profiler import memory_usage
from sqlalchemy import text

from services.assets.main import asset_history
from services.incidents.main import related_assets
from services.users_identity.main import users
from shared.db import SessionLocal, engine
from shared.models import Role
from shared.schemas import HistoryView, UserView

SEED = [
    """INSERT INTO users (id, full_name, username, email, password_hash, department, role, account_status, created_at)
       SELECT n, 'Profile User', 'user' || n, 'user' || n || '@example.com', repeat('x', 97),
              'Lab', 'Security Analyst', 'Active', now() FROM generate_series(1, 2000) n""",
    """INSERT INTO assets (id, name, asset_type, ip_address, department, owner_id, criticality, status)
       SELECT n, 'Asset ' || n, 'Server', '127.0.0.1', 'Lab', 1, 'High', 'Active'
       FROM generate_series(1, 500) n""",
    """INSERT INTO asset_history (asset_id, action, snapshot, created_at)
       SELECT n % 10 + 1, 'created', '{}', now() FROM generate_series(1, 150000) n""",
    """INSERT INTO incidents (title, description, category, severity, reporter_id, asset_id,
                              assigned_analyst_id, status, created_at)
       SELECT 'Profile incident', 'Synthetic', 'Lab', 'High', 1, n % 500 + 1,
              CASE WHEN n % 3 = 0 THEN 1 ELSE n % 1000 + 2 END, 'Open', now()
       FROM generate_series(1, 150000) n""",
    'VACUUM ANALYZE asset_history',
    'VACUUM ANALYZE incidents',
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    parser.add_argument('--seed', action='store_true')
    args = parser.parse_args()
    if not (engine.url.database or '').startswith('joseph_435_profile_'):
        parser.error('Requires a dedicated joseph_435_profile_* database')
    args.output.mkdir(parents=True, exist_ok=True)
    if args.seed:
        with engine.begin() as db:
            for statement in SEED[:-2]:
                db.execute(text(statement))
        with engine.connect().execution_options(isolation_level='AUTOCOMMIT') as db:
            for statement in SEED[-2:]:
                db.execute(text(statement))

    actor = {'id': 1, 'role': Role.ADMIN}
    with SessionLocal() as db:
        tasks = [
            ('users', users, lambda: [UserView.model_validate(row) for row in users(200, 0, actor, db)]),
            ('assets', asset_history, lambda: [HistoryView.model_validate(row)
                                              for row in asset_history(2, 100, 5000, actor, db)]),
            ('incidents', related_assets, lambda: related_assets(1, db)['asset_ids']),
        ]
        for name, function, operation in tasks:
            def workload():
                for _ in range(40):
                    operation()

            result = operation()
            assert result
            timings = []
            for _ in range(5):
                start = perf_counter()
                workload()
                timings.append(perf_counter() - start)
            with (args.output / f'{name}.txt').open('w') as report:
                print(f'Rows: {len(result)}. Seconds per 40 requests: {timings}; median={median(timings):.6f}', file=report)
                cpu = cProfile.Profile()
                cpu.runcall(workload)
                pstats.Stats(cpu, stream=report).strip_dirs().sort_stats('cumulative').print_stats(20)
                lines = LineProfiler(function)
                lines.runcall(workload)
                lines.print_stats(stream=report)
                samples = memory_usage((workload, (), {}), interval=0.01)
                print(f'RSS MiB: first={samples[0]:.3f} peak={max(samples):.3f}', file=report)
        with (args.output / 'query-plans.txt').open('w') as report:
            for query in (
                'SELECT * FROM asset_history WHERE asset_id = 2 ORDER BY id LIMIT 100 OFFSET 5000',
                'SELECT DISTINCT asset_id FROM incidents WHERE assigned_analyst_id = 1',
            ):
                print(query, file=report)
                result = db.execute(text(f'EXPLAIN (ANALYZE, BUFFERS) {query}'))
                print(*[row[0] for row in result], sep='\n', file=report)
    engine.dispose()


if __name__ == '__main__':
    main()

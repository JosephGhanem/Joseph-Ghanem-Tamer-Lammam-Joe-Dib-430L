"""Export actual evidence-session SQL results, excluding credentials and tokens."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import psycopg
from psycopg import sql
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'docs/evidence/sprint1/database-snapshots.json'
TABLES = ['users', 'assets', 'incidents', 'investigation_notes', 'asset_history',
          'threats', 'logs', 'audit_receipts', 'vulnerabilities', 'notifications',
          'notification_receipts', 'playbooks', 'response_actions', 'action_history']


def main():
    label = sys.argv[1]
    tables = sys.argv[2:] or TABLES
    if any(name not in TABLES for name in tables):
        raise SystemExit('Unknown evidence table')
    session = json.loads((ROOT / '_local/sprint1-session.json').read_text())
    url = make_url(session['env']['DATABASE_URL'])
    if not url.database.startswith('joseph_435_evidence_'):
        raise SystemExit('Only a disposable evidence database may be exported')
    snapshot = {'label': label, 'captured_at': datetime.now(timezone.utc).isoformat(), 'queries': {}}
    with psycopg.connect(host=url.host, dbname=url.database, user=url.username) as db:
        for table in tables:
            columns = [row[0] for row in db.execute(
                "SELECT column_name FROM information_schema.columns WHERE table_schema='public' AND table_name=%s ORDER BY ordinal_position",
                (table,)) if row[0] != 'password_hash']
            query = sql.SQL('SELECT {} FROM {} ORDER BY 1').format(
                sql.SQL(', ').join(map(sql.Identifier, columns)), sql.Identifier(table))
            cursor = db.execute(query)
            rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
            snapshot['queries'][table] = {'sql': query.as_string(db), 'rows': rows}
        if label == 'schema-and-final-records':
            for name, query in {
                'schema': "SELECT table_name,column_name,data_type,is_nullable FROM information_schema.columns WHERE table_schema='public' ORDER BY table_name,ordinal_position",
                'keys': "SELECT tc.table_name,tc.constraint_name,tc.constraint_type,kcu.column_name,ccu.table_name AS referenced_table,ccu.column_name AS referenced_column FROM information_schema.table_constraints tc LEFT JOIN information_schema.key_column_usage kcu ON tc.constraint_name=kcu.constraint_name AND tc.constraint_schema=kcu.constraint_schema LEFT JOIN information_schema.constraint_column_usage ccu ON tc.constraint_name=ccu.constraint_name AND tc.constraint_schema=ccu.constraint_schema WHERE tc.table_schema='public' AND tc.constraint_type IN ('PRIMARY KEY','FOREIGN KEY','UNIQUE') ORDER BY tc.table_name,tc.constraint_name,kcu.ordinal_position",
                'delivery': "SELECT source_service,target,count(*) AS total,count(*) FILTER(WHERE delivered_at IS NULL) AS pending FROM integration_outbox GROUP BY source_service,target ORDER BY source_service,target",
            }.items():
                cursor = db.execute(query)
                columns = [column.name for column in cursor.description]
                snapshot['queries'][name] = {'sql': query, 'rows': [dict(zip(columns, row)) for row in cursor.fetchall()]}
    data = json.loads(DEST.read_text()) if DEST.exists() else {'source': 'Actual SELECT results from an isolated PostgreSQL evidence session; password hashes excluded.', 'snapshots': []}
    data['snapshots'].append(snapshot)
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(json.dumps(data, indent=2, default=str) + '\n')


if __name__ == '__main__':
    main()

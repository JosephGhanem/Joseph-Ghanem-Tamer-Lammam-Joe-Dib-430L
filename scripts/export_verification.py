"""Export safe summaries from genuine local execution, excluding credentials and tokens."""
import json
from pathlib import Path
from sqlalchemy import func, inspect, select
from shared.db import SessionLocal, engine
from shared.models import Asset, Incident, InvestigationNote, OutboxEvent, User

ROOT=Path(__file__).resolve().parents[1]


def main():
    directory=ROOT/'docs/evidence'
    directory.mkdir(exist_ok=True)
    report=json.loads((ROOT/'_local/newman-results.json').read_text())
    summary={'source':'Actual Newman execution against three local HTTP services','timings':report['run']['timings'],'stats':report['run']['stats'],'failures':len(report['run']['failures']),'requests':[{'name':item['item']['name'],'method':item['request']['method'],'status':item['response']['code'],'assertions':[{'name':a['assertion'],'passed':not bool(a.get('error'))} for a in item.get('assertions',[])]} for item in report['run']['executions']]}
    (directory/'postman-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    smoke=json.loads((ROOT/'_local/smoke-results.json').read_text())
    # The smoke script already excludes access tokens and never records request passwords.
    (directory/'http-smoke.json').write_text(json.dumps(smoke,indent=2)+'\n')
    inspector=inspect(engine)
    tables={}
    for table in inspector.get_table_names():
        tables[table]={'columns':[{'name':col['name'],'type':str(col['type']),'nullable':col['nullable']} for col in inspector.get_columns(table)],'primary_key':inspector.get_pk_constraint(table)['constrained_columns'],'foreign_keys':[{'columns':fk['constrained_columns'],'references':fk['referred_table'],'referenced_columns':fk['referred_columns']} for fk in inspector.get_foreign_keys(table)]}
    with SessionLocal() as db:
        counts={model.__tablename__:db.scalar(select(func.count()).select_from(model)) for model in [User,Asset,Incident,InvestigationNote,OutboxEvent]}
        pending=db.scalar(select(func.count()).select_from(OutboxEvent).where(OutboxEvent.delivered_at.is_(None)))
        incidents=[{'id':row.id,'status':row.status,'assigned_analyst_id':row.assigned_analyst_id,'resolved_at':row.resolved_at.isoformat() if row.resolved_at else None} for row in db.scalars(select(Incident).order_by(Incident.id)).all()]
    (directory/'database-summary.json').write_text(json.dumps({'source':'Inspection of the actual migrated local project database','tables':tables,'record_counts':counts,'pending_outbox_events':pending,'synthetic_incidents':incidents},indent=2)+'\n')
    print(f'Exported sanitized evidence: {len(summary["requests"])} Postman requests; {summary["failures"]} failures; {len(tables)} actual database tables.')


if __name__=='__main__':
    main()

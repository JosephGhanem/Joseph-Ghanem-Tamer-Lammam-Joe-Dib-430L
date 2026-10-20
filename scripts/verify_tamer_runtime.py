"""Record real HTTP/database verification without exporting private credentials."""
import json
import secrets
import time
from pathlib import Path

import httpx
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError

from services.audit_logging.models import AuditLog
from services.threat_intelligence.models import Threat
from services.vulnerabilities.models import Vulnerability
from shared.config import settings
from shared.db import SessionLocal
from shared.models import Asset, Incident, OutboxEvent, User, now

ROOT = Path(__file__).resolve().parents[1]
P = '/Tamer-Lammam'


def main():
    credentials=json.loads((ROOT/'_local/demo-credentials.json').read_text())
    account=credentials['admin']
    with httpx.Client(timeout=10) as client:
        login=client.post('http://127.0.0.1:8001/Joseph-Ghanem/users/login',json={'identifier':account['username'],'password':account['password']})
        login.raise_for_status()
        headers={'Authorization':'Bearer '+login.json()['access_token']}
        suffix=secrets.token_hex(6)
        response=client.post('http://127.0.0.1:8001/Joseph-Ghanem/users/register',headers=headers,
            json={'full_name':'Synthetic audit lifecycle','username':'audit_'+suffix,'email':'audit_'+suffix+'@example.com',
                  'password':secrets.token_urlsafe(24)+'Aa1!','department':'Demo'})
        response.raise_for_status(); user_id=response.json()['id']
        changed=client.put(f'http://127.0.0.1:8001/Joseph-Ghanem/users/{user_id}/role',headers=headers,json={'role':'Security Analyst'})
        changed.raise_for_status()
        deleted=client.delete(f'http://127.0.0.1:8001/Joseph-Ghanem/users/{user_id}',headers=headers)
        deleted.raise_for_status()
        original_description='  Original queued event after actor deletion.  '
        historical=client.post('http://127.0.0.1:8005'+P+'/logs',
            headers={'X-Service-Key':settings().service_secret,'Idempotency-Key':'runtime-delayed-'+suffix},
            json={'user_id':user_id,'action':'delayed_actor_event','description':original_description,
                  'severity':'Information','related_service':'users','timestamp':now().isoformat()})
        historical.raise_for_status()
        assert historical.json()['user_id'] is None and historical.json()['original_user_id']==user_id
        assert historical.json()['description']==original_description
        deadline=time.monotonic()+20
        while True:
            with SessionLocal() as db:
                pending=db.scalar(select(func.count()).select_from(OutboxEvent).where(OutboxEvent.target=='audit',OutboxEvent.delivered_at.is_(None)))
            if not pending:
                break
            if time.monotonic()>deadline:
                raise RuntimeError('Audit events remain pending; inspect the worker before claiming delivery')
            time.sleep(0.25)
        reports={}
        for name in ['summary','incidents','assets','threats','activity','vulnerabilities']:
            response=client.get('http://127.0.0.1:8006'+P+'/reports/'+name,headers=headers)
            expected=200
            if response.status_code!=expected:
                raise RuntimeError(f'{name}: expected {expected}, got {response.status_code}')
            reports[name]={'status':response.status_code,'body':response.json()}
    with SessionLocal() as db:
        counts={name:db.scalar(select(func.count()).select_from(model)) for name,model in [('users',User),('assets',Asset),('incidents',Incident),('threats',Threat),('logs',AuditLog),('vulnerabilities',Vulnerability)]}
        assert reports['summary']['body']['users']==counts['users']
        assert reports['assets']['body']['total_assets']==counts['assets']
        assert reports['incidents']['body']['total_incidents']==counts['incidents']
        assert reports['threats']['body']['total_threats']==counts['threats']
        assert reports['activity']['body']['total_activities']==counts['logs']
        vulnerability_report=reports['vulnerabilities']['body']
        assert vulnerability_report['total_vulnerabilities']==counts['vulnerabilities']
        assert vulnerability_report['by_severity']==dict(db.execute(select(Vulnerability.severity,func.count()).group_by(Vulnerability.severity)).all())
        assert vulnerability_report['by_status']==dict(db.execute(select(Vulnerability.status,func.count()).group_by(Vulnerability.status)).all())
        assert vulnerability_report['critical_vulnerabilities']==db.scalar(select(func.count()).select_from(Vulnerability).where(Vulnerability.severity=='Critical'))
        actions=dict(db.execute(select(AuditLog.action,func.count()).group_by(AuditLog.action)).all())
        for action in ['login_succeeded','login_failed','user_registered','user_deleted','role_updated','permission_denied','asset_created','incident_created','threat_created','threat_updated','threat_deleted']:
            assert actions.get(action,0)>0,action+' was not delivered'
        assert reports['activity']['body']['login_attempts']==actions['login_succeeded']+actions['login_failed']
        schema=[dict(row) for row in db.execute(text("SELECT table_name,column_name,data_type,is_nullable FROM information_schema.columns WHERE table_schema='public' AND table_name IN ('threats','logs','audit_receipts') ORDER BY table_name,ordinal_position")).mappings()]
        samples={'threats':[{'id':row.id,'threat_type':row.threat_type,'threat_value':row.threat_value,'severity':row.severity} for row in db.scalars(select(Threat).order_by(Threat.id).limit(5))],
                 'logs':[{'id':row.id,'user_id':row.user_id,'action':row.action,'description':row.description,'timestamp':row.timestamp.isoformat()} for row in db.scalars(select(AuditLog).order_by(AuditLog.id).limit(5))]}
        original=db.scalar(select(AuditLog).order_by(AuditLog.id)); original_id=original.id; description=original.description
        blocked=False
        try:
            db.execute(text('UPDATE logs SET description=:description WHERE id=:id'),{'description':'Should be blocked','id':original_id})
        except IntegrityError:
            blocked=True; db.rollback()
        assert blocked and db.get(AuditLog,original_id).description==description
    private=json.loads((ROOT/'_local/tamer-newman-private.json').read_text())
    summary={'captured_at':now().isoformat(),'scope':'Actual running local services and PostgreSQL; source secrets omitted',
             'newman':{'requests':private['run']['stats']['requests'],'assertions':private['run']['stats']['assertions'],
                       'executions':[{'name':entry['item']['name'],'method':entry['request']['method'],'status':entry['response']['code']} for entry in private['run']['executions']]},
             'database_counts':counts,'database_schema':schema,'database_samples':samples,'audit_actions':actions,
             'pending_audit_events':pending,'database_update_rejected':blocked,'reports':reports,
             'delayed_actor_event':historical.json(),
             'vulnerability_integration':'Live HTTP integration with Joe-Dib/vulnerabilities verified; totals, severity groups, status groups, and critical count match PostgreSQL.'}
    output=ROOT/'docs/evidence/tamer-runtime.json'
    output.write_text(json.dumps(summary,indent=2)+'\n')
    print('Verified actual report counts against PostgreSQL, mandatory event delivery, and immutable audit records.')
    print('Sanitized runtime evidence saved to docs/evidence/tamer-runtime.json; no credentials exported.')


if __name__=='__main__':
    main()

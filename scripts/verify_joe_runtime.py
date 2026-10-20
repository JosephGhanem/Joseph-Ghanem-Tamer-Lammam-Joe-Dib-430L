"""Exercise real integrations and photograph a viewer of actual PostgreSQL queries."""
import html
import json
import os
import secrets
import sys
from pathlib import Path
import httpx
from sqlalchemy import text
from shared.db import SessionLocal
from shared.models import now

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT/'docs/evidence/joe-runtime'
sys.path.insert(0, str(ROOT/'_local/browser-python'))
from playwright.sync_api import sync_playwright


def main():
    from scripts.deliver_events import deliver
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    accounts=json.loads((ROOT/'_local/demo-credentials.json').read_text())
    outcomes=[]
    with httpx.Client(timeout=15) as client:
        tokens={}
        for role, account in accounts.items():
            r=client.post('http://127.0.0.1:8001/Joseph-Ghanem/users/login',json={'identifier':account['username'],'password':account['password']})
            r.raise_for_status(); tokens[role]=r.json()['access_token']

        def call(port,method,path,body=None,role='admin',expected=200):
            r=client.request(method,f'http://127.0.0.1:{port}'+path,json=body,headers={'Authorization':'Bearer '+tokens[role]})
            if r.status_code != expected:
                raise RuntimeError(f'{method} {path}: expected {expected}, got {r.status_code}')
            data=r.json() if r.content else None
            outcomes.append({'method':method,'path':path,'status':r.status_code,'response':data})
            return data

        asset=call(8002,'POST','/Joseph-Ghanem/assets',{'name':'Joe runtime synthetic asset','asset_type':'Server',
                   'ip_address':'192.0.2.79','department':'Lab','owner_id':accounts['employee']['id'],'criticality':'High'},expected=201)
        incident=call(8003,'POST','/Joseph-Ghanem/incidents',{'title':'Joe runtime synthetic incident','description':'Live integration test',
                      'category':'Malware','severity':'High','reporter_id':accounts['employee']['id'],'asset_id':asset['id']},role='employee',expected=201)
        call(8003,'PUT',f'/Joseph-Ghanem/incidents/{incident["id"]}/assign',{'analyst_id':accounts['analyst']['id']})
        threat=call(8004,'POST','/Tamer-Lammam/threats',{'threat_type':'Domain','threat_value':'joe-'+secrets.token_hex(5)+'.example',
                    'description':'Synthetic local indicator','severity':'High','source':'Joe runtime verification'},expected=201)
        vulnerability=call(8007,'POST','/Joe-Dib/vulnerabilities',{'title':'Joe runtime synthetic finding','description':'Live report-source test',
                    'cve_identifier':'CVE-2026-10002','cvss_score':9.0,'severity':'Critical','asset_id':asset['id'],'discovery_source':'Joe runtime lab'},expected=201)
        # Produce real security and system notifications as well as assignment,
        # threat, and vulnerability alerts. No unknown-user notification is made.
        call(8001,'POST','/Joseph-Ghanem/users/login',{'identifier':accounts['employee']['username'],'password':'Known-Incorrect-123!'},expected=401)
        with SessionLocal() as db:
            role=db.scalar(text('SELECT role FROM users WHERE id=:id'),{'id':accounts['employee']['id']})
        call(8001,'PUT',f'/Joseph-Ghanem/users/{accounts["employee"]["id"]}/role',{'role':role})
        delivery=[]
        for _ in range(4):
            delivery.append(deliver(limit=1000))
        notifications=call(8008,'GET','/Joe-Dib/notifications/search?limit=200')
        kinds={r['notification_type'] for r in notifications}
        assert {'Incident Assignment','Security Alert','System Notification','Threat Alert','Vulnerability Alert'} <= kinds
        assignment=[r for r in notifications if r['notification_type']=='Incident Assignment' and f'Incident {incident["id"]} ' in r['message']]
        assert len(assignment)==1
        audit=call(8005,'GET','/Tamer-Lammam/logs/search?related_service=vulnerabilities&action=vulnerability_created&limit=200')
        assert any(r['description']==f'Vulnerability {vulnerability["id"]}' for r in audit)
        report=call(8006,'GET','/Tamer-Lammam/reports/vulnerabilities',role='auditor')
        with SessionLocal() as db:
            count=db.scalar(text('SELECT count(*) FROM vulnerabilities'))
        assert report['total_vulnerabilities']==count
        # Deliberate no-result search; existing user without notifications is
        # checked separately without assuming a never-used seed account.
        empty=call(8008,'GET',f'/Joe-Dib/notifications/user/{accounts["auditor"]["id"]}',role='auditor')
        assert empty==[]

    queries={
        'schema': "SELECT table_name, column_name, data_type, is_nullable FROM information_schema.columns WHERE table_schema='public' AND table_name IN ('vulnerabilities','notifications','playbooks','response_actions','action_history','notification_receipts') ORDER BY table_name, ordinal_position",
        'relationships': "SELECT table_name, constraint_name, constraint_type FROM information_schema.table_constraints WHERE table_schema='public' AND table_name IN ('vulnerabilities','notifications','playbooks','response_actions','action_history','notification_receipts') ORDER BY table_name, constraint_type, constraint_name",
        'vulnerabilities': 'SELECT * FROM vulnerabilities ORDER BY id DESC LIMIT 6',
        'notifications': 'SELECT id,user_id,title,notification_type,severity,status,created_at,read_at FROM notifications ORDER BY id DESC LIMIT 10',
        'playbooks': 'SELECT * FROM playbooks ORDER BY id DESC LIMIT 4',
        'response-actions': 'SELECT * FROM response_actions ORDER BY id DESC LIMIT 6',
        'action-history': 'SELECT * FROM action_history ORDER BY id DESC LIMIT 12',
        'delivery': "SELECT target,count(*) AS total,count(*) FILTER (WHERE delivered_at IS NULL) AS pending FROM integration_outbox GROUP BY target ORDER BY target",
    }
    snapshot={}
    with SessionLocal() as db:
        for label,query in queries.items():
            snapshot[label]={'query':query,'rows':[dict(row) for row in db.execute(text(query)).mappings()]}
    serial=json.loads(json.dumps(snapshot,default=str))
    (EVIDENCE/'database.json').write_text(json.dumps({'captured_at':now().isoformat(),'queries':serial},indent=2)+'\n')
    screenshots=[]
    with sync_playwright() as playwright:
        browser=playwright.chromium.launch(executable_path=os.environ.get('CHROME_PATH','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'),headless=True)
        try:
            page=browser.new_page(viewport={'width':1600,'height':1000},device_scale_factor=1)
            for label,result in serial.items():
                # The viewer shows actual SELECT results, not a simulated DB UI.
                table=''
                if result['rows']:
                    columns=list(result['rows'][0])
                    table='<table><thead><tr>'+''.join('<th>'+html.escape(k)+'</th>' for k in columns)+'</tr></thead><tbody>'
                    for row in result['rows']:
                        table+='<tr>'+''.join('<td>'+html.escape(str(row[k]))+'</td>' for k in columns)+'</tr>'
                    table+='</tbody></table>'
                document='<html><head><meta charset="utf-8"><style>body{font:16px system-ui;margin:32px;color:#14263a}pre{white-space:pre-wrap;background:#eef3f7;padding:20px}table{border-collapse:collapse;font-size:13px;width:100%}td,th{border:1px solid #aab;padding:8px;text-align:left;overflow-wrap:anywhere;max-width:250px}th{background:#eef3f7}</style></head><body><h1>Joe Dib — PostgreSQL '+html.escape(label)+'</h1><p>Actual local database query export, viewed in Chrome. This viewer is generated from SQLAlchemy SELECT results; it is not pgAdmin or Postman.</p><pre>'+html.escape(result['query'])+'</pre>'+table+'</body></html>'
                path=EVIDENCE/(label+'.html'); path.write_text(document)
                page.goto(path.as_uri())
                page.screenshot(path=str(EVIDENCE/(label+'.png')),full_page=True)
                screenshots.append({'caption':'Joe Dib — PostgreSQL '+label,'file':label+'.png','viewer':label+'.html'})
        finally:
            browser.close()
    (EVIDENCE/'verification.json').write_text(json.dumps({'captured_at':now().isoformat(),'checks':outcomes,'delivery':delivery,
         'report_matches_postgresql':True,'all_five_notification_types_present':True,'screenshots':screenshots},indent=2)+'\n')
    gallery=['# Live integrations and PostgreSQL evidence (Joe Dib)','',
             'Real HTTP operations exercised incident assignment → notification, threat creation → alert, vulnerability registration → alert and audit delivery, '
             'known-account failed login → security alert, account management → system notification, and report aggregation → actual PostgreSQL count. '
             'The database screenshots show a simple Chrome viewer of actual SQL query results; they are not screenshots of pgAdmin or Postman. '
             'Raw queries and returned rows are preserved in `database.json`; HTTP results are in `verification.json`.','']
    for screenshot in screenshots:
        gallery.extend(['## '+screenshot['caption'],'',f'![{screenshot["caption"]}]({screenshot["file"]})',''])
    (EVIDENCE/'README.md').write_text('\n'.join(gallery))
    print(f'Live integrations verified; report matches {count} PostgreSQL vulnerabilities. Saved {len(screenshots)} database screenshots.')


if __name__ == '__main__':
    main()

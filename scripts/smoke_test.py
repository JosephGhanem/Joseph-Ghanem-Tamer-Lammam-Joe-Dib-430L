"""Exercise running processes over real HTTP; write sanitized execution evidence."""
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
import httpx
from shared.config import PREFIX, settings

ROOT = Path(__file__).resolve().parents[1]


def main():
    cfg = settings()
    accounts = json.loads((ROOT / '_local/demo-credentials.json').read_text())
    transcript = []
    with httpx.Client(timeout=10) as client:
        def call(base, method, route, *, actor=None, body=None, expected=200):
            headers = {'Authorization':'Bearer '+tokens[actor]} if actor else {}
            response = client.request(method, base+PREFIX+route, json=body, headers=headers)
            payload = response.json() if response.content else None
            safe = {k: v for k, v in payload.items() if k != 'access_token'} if isinstance(payload, dict) else payload
            transcript.append({'method':method,'route':PREFIX+route,'actor':actor,'status':response.status_code,'response':safe})
            if response.status_code != expected:
                raise AssertionError(f'{method} {route}: expected {expected}, got {response.status_code}: {safe}')
            return payload
        tokens = {}
        for base in [cfg.users_url, cfg.assets_url, cfg.incidents_url]:
            call(base, 'GET', '/health')
        for role, account in accounts.items():
            payload = call(cfg.users_url,'POST','/users/login',body={'identifier':account['username'],'password':account['password']})
            tokens[role] = payload['access_token']
        call(cfg.users_url,'POST','/users/login',body={'identifier':accounts['admin']['username'],'password':'incorrect'},expected=401)
        call(cfg.users_url,'GET','/users',actor='auditor')
        call(cfg.assets_url,'GET','/assets',actor='employee',expected=403)
        suffix=uuid4().hex[:8]
        asset=call(cfg.assets_url,'POST','/assets',actor='admin',body={'name':'Smoke server '+suffix,'asset_type':'Server','ip_address':'192.0.2.10','department':'Demo','owner_id':accounts['employee']['id'],'criticality':'High'},expected=201)
        aid=asset['id']
        call(cfg.assets_url,'GET','/assets/search?name=Smoke',actor='auditor')
        call(cfg.assets_url,'PUT',f'/assets/{aid}',actor='admin',body={'status':'Under Maintenance'})
        incident=call(cfg.incidents_url,'POST','/incidents',actor='employee',body={'title':'Smoke incident '+suffix,'description':'Synthetic local verification','category':'Unauthorized access','severity':'High','reporter_id':accounts['employee']['id'],'asset_id':aid},expected=201)
        iid=incident['id']
        call(cfg.incidents_url,'PUT',f'/incidents/{iid}/assign',actor='employee',body={'analyst_id':accounts['analyst']['id']},expected=403)
        call(cfg.incidents_url,'PUT',f'/incidents/{iid}/assign',actor='admin',body={'analyst_id':accounts['analyst']['id']})
        call(cfg.assets_url,'GET',f'/assets/{aid}',actor='analyst')
        call(cfg.incidents_url,'PUT',f'/incidents/{iid}/status',actor='analyst',body={'status':'Closed'},expected=409)
        call(cfg.incidents_url,'POST',f'/incidents/{iid}/notes',actor='analyst',body={'content':'Reviewed synthetic evidence; no real incident.'},expected=201)
        for state in ['Under Investigation','Mitigated','Resolved','Closed']:
            call(cfg.incidents_url,'PUT',f'/incidents/{iid}/status',actor='analyst',body={'status':state})
        call(cfg.incidents_url,'GET',f'/incidents/{iid}',actor='employee')
        call(cfg.assets_url,'DELETE',f'/assets/{aid}',actor='admin',expected=409)
        call(cfg.assets_url,'GET',f'/assets/{aid}/history',actor='admin')
    target = ROOT / '_local/smoke-results.json'
    target.write_text(json.dumps({'executed_at':datetime.now(timezone.utc).isoformat(),'requests':transcript,'result':'passed'},indent=2)+'\n')
    print(f'Passed {len(transcript)} real HTTP requests across three running services. Sanitized results: _local/smoke-results.json')


if __name__ == '__main__':
    main()

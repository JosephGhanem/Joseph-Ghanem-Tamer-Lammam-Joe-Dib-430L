"""Export actual OpenAPI schemas and a repeatable Postman collection; no secrets."""
import json
from pathlib import Path

from services.audit_logging.main import app as logs_app
from services.security_reports.main import app as reports_app
from services.threat_intelligence.main import app as threats_app

ROOT = Path(__file__).resolve().parents[1]
P = '/Tamer-Lammam'


def main():
    items = []

    def request(name, service, method, path, status, role='admin', body=None, checks=(), save=None, headers=None):
        tests = [f'pm.test("HTTP {status}", function () {{ pm.response.to.have.status({status}); }});']
        if save:
            tests.append(f'if (pm.response.code === {status}) pm.environment.set("{save}", pm.response.json().id);')
        tests.extend(checks)
        definition = {'method':method, 'url':'{{'+service+'_url}}'+path,
                      'description':name+'. Expected HTTP '+str(status)+'. Executes against running services; synthetic data is labeled and created by this collection.',
                      'header':[{'key':'Content-Type','value':'application/json'}] + (headers or [])}
        if role:
            definition['auth']={'type':'bearer','bearer':[{'key':'token','value':'{{'+role+'_token}}','type':'string'}]}
        else:
            definition['auth']={'type':'noauth'}
        if body is not None:
            definition['body']={'mode':'raw','raw':json.dumps(body,indent=2),'options':{'raw':{'language':'json'}}}
        items.append({'name':name,'request':definition,'event':[{'listen':'test','script':{'type':'text/javascript','exec':tests}}]})

    for role in ['admin','analyst','employee','auditor']:
        request('Login '+role,'users','POST','/Joseph-Ghanem/users/login',200,role=None,
                body={'identifier':'{{'+role+'_username}}','password':'{{'+role+'_password}}'},
                checks=[f'if (pm.response.code === 200) pm.environment.set("{role}_token", pm.response.json().access_token);'])
    request('Reject failed login','users','POST','/Joseph-Ghanem/users/login',401,role=None,
            body={'identifier':'{{employee_username}}','password':'Deliberately-Incorrect-123!'})
    request('Create synthetic reporting asset','assets','POST','/Joseph-Ghanem/assets',201,
            body={'name':'Tamer report asset {{run_id}}','asset_type':'Server','ip_address':'192.0.2.25','department':'Demo',
                  'owner_id':'{{employee_id}}','criticality':'Critical'},save='report_asset_id')
    request('Create synthetic reporting incident','incidents','POST','/Joseph-Ghanem/incidents',201,
            body={'title':'Tamer verification incident {{run_id}}','description':'Synthetic local report verification.',
                  'category':'Verification','severity':'High','reporter_id':'{{admin_id}}','asset_id':'{{report_asset_id}}'})
    finding={'title':'Tamer report finding {{run_id}}','description':'Synthetic finding for actual report-source verification.',
             'cve_identifier':'CVE-2026-10001','cvss_score':9.5,'severity':'Critical',
             'asset_id':'{{report_asset_id}}','discovery_source':'Tamer verification lab'}
    request('Create critical vulnerability through Joe API','vulnerabilities','POST','/Joe-Dib/vulnerabilities',201,body=finding,save='critical_vulnerability_id')
    request('Create medium vulnerability through Joe API','vulnerabilities','POST','/Joe-Dib/vulnerabilities',201,
            body={**finding,'title':'Second synthetic finding {{run_id}}','severity':'Medium','cvss_score':5.0},save='medium_vulnerability_id')
    request('Advance second vulnerability for status grouping','vulnerabilities','PUT','/Joe-Dib/vulnerabilities/{{medium_vulnerability_id}}',200,
            body={'status':'Under Investigation'})
    base={'threat_type':'Domain','threat_value':'{{run_id}}.example','description':'Synthetic lab indicator; no real malicious domain is asserted.','severity':'Critical','source':'Tamer local verification'}
    request('Create domain threat','threats','POST',P+'/threats',201,body=base,save='threat_id')
    request('Reject duplicate indicator','threats','POST',P+'/threats',409,body=base)
    request('Create IPv6 threat','threats','POST',P+'/threats',201,body={**base,'threat_type':'IP Address','threat_value':'{{ip_indicator}}','severity':'High'})
    request('Create file hash threat','threats','POST',P+'/threats',201,body={**base,'threat_type':'File Hash','threat_value':'{{hash_indicator}}','severity':'Medium'})
    request('Reject invalid IP','threats','POST',P+'/threats',422,body={**base,'threat_type':'IP Address','threat_value':'999.1.1.1'})
    request('Reject URL as domain','threats','POST',P+'/threats',422,body={**base,'threat_value':'https://example.com/path'})
    request('Reject invalid hash','threats','POST',P+'/threats',422,body={**base,'threat_type':'File Hash','threat_value':'invalid'})
    request('Reject invalid severity','threats','POST',P+'/threats',422,body={**base,'severity':'Urgent'})
    request('Reject missing required fields','threats','POST',P+'/threats',422,body={})
    request('Reject analyst threat creation','threats','POST',P+'/threats',403,role='analyst',body=base)
    request('Reject missing authentication','threats','GET',P+'/threats',401,role=None)
    request('List threats','threats','GET',P+'/threats?limit=200',200)
    request('Auditor can list threats','threats','GET',P+'/threats',200,role='auditor')
    request('Employee cannot read threats','threats','GET',P+'/threats',403,role='employee')
    request('Retrieve threat','threats','GET',P+'/threats/{{threat_id}}',200,role='analyst')
    request('Missing threat','threats','GET',P+'/threats/2147483647',404)
    request('Search threats by type value severity source','threats','GET',P+'/threats/search?threat_type=Domain&threat_value={{run_id}}.example&severity=Critical&source=Tamer',200)
    request('Auditor search denied by selected matrix','threats','GET',P+'/threats/search',403,role='auditor')
    request('Update threat','threats','PUT',P+'/threats/{{threat_id}}',200,body={'description':'Synthetic indicator reviewed during local testing.','severity':'High','source':'Tamer reviewed lab'})
    request('Reject analyst update','threats','PUT',P+'/threats/{{threat_id}}',403,role='analyst',body={'severity':'Low'})
    request('Reject empty update','threats','PUT',P+'/threats/{{threat_id}}',422,body={})
    request('Create removable threat','threats','POST',P+'/threats',201,body={**base,'threat_value':'delete-{{run_id}}.example'},save='delete_threat_id')
    request('Reject analyst deletion','threats','DELETE',P+'/threats/{{delete_threat_id}}',403,role='analyst')
    request('Delete threat','threats','DELETE',P+'/threats/{{delete_threat_id}}',204)
    request('Deleted threat is missing','threats','GET',P+'/threats/{{delete_threat_id}}',404)
    log={'user_id':'{{employee_id}}','action':'manual_review','description':'Synthetic audit record created through the administrator API.','severity':'Information','related_service':'tamer_verification'}
    request('Create administrator log','logs','POST',P+'/logs',201,body=log,save='log_id')
    request('Reject analyst log creation','logs','POST',P+'/logs',403,role='analyst',body=log)
    request('Reject invalid log severity','logs','POST',P+'/logs',422,body={**log,'severity':'High'})
    request('List logs','logs','GET',P+'/logs?limit=200',200,role='auditor')
    request('Analyst cannot list all logs','logs','GET',P+'/logs',403,role='analyst')
    request('Retrieve log','logs','GET',P+'/logs/{{log_id}}',200,role='analyst')
    request('Missing log','logs','GET',P+'/logs/2147483647',404)
    request('Search logs by combined filters','logs','GET',P+'/logs/search?user_id={{employee_id}}&action=manual_review&severity=Information&related_service=tamer_verification',200,role='auditor')
    request('Analyst can search logs','logs','GET',P+'/logs/search?action=login_failed',200,role='analyst')
    request('Reject invalid search date','logs','GET',P+'/logs/search?date=invalid',422)
    request('Retrieve logs by user','logs','GET',P+'/logs/user/{{employee_id}}',200,role='auditor')
    request('Create existing user with no personal activity','users','POST','/Joseph-Ghanem/users/register',201,
            body={'full_name':'Synthetic empty-log user','username':'empty_{{run_id}}','email':'empty_{{run_id}}@example.com',
                  'password':'Synthetic-Only-123!','department':'Demo','role':'Regular Employee/User'},save='empty_user_id')
    request('Existing user with no logs','logs','GET',P+'/logs/user/{{empty_user_id}}',200,role='auditor',
            checks=['pm.test("Empty user history", function () { pm.expect(pm.response.json()).to.eql([]); });'])
    request('Missing log user','logs','GET',P+'/logs/user/2147483647',404)
    request('Logs have no update API','logs','PUT',P+'/logs/{{log_id}}',405,body={'description':'tampering attempt'})
    request('Reject auditor log deletion','logs','DELETE',P+'/logs/{{log_id}}',403,role='auditor')
    request('Delete log as administrator','logs','DELETE',P+'/logs/{{log_id}}',204)
    service_headers=[{'key':'X-Service-Key','value':'{{service_key}}'},{'key':'Idempotency-Key','value':'tamer-collection-{{run_id}}'}]
    event={**log,'action':'verified_delivery','timestamp':'{{event_time}}'}
    request('Service audit delivery','logs','POST',P+'/logs',201,role=None,body=event,headers=service_headers,save='delivery_log_id')
    request('Service retry is deduplicated','logs','POST',P+'/logs',200,role=None,body=event,headers=service_headers)
    request('Conflicting retry key rejected','logs','POST',P+'/logs',409,role=None,body={**event,'action':'changed_action'},headers=service_headers)
    for name in ['summary','incidents','assets','threats','activity']:
        request('Generate '+name+' report','reports','GET',P+'/reports/'+name,200,role='auditor')
    request('Generate vulnerabilities report from Joe API','reports','GET',P+'/reports/vulnerabilities',200,role='auditor',
            checks=['pm.test("Actual findings are counted", function () { const r=pm.response.json(); pm.expect(r.total_vulnerabilities).to.be.at.least(2); pm.expect(r.critical_vulnerabilities).to.be.at.least(1); pm.expect(r.by_severity.Medium).to.be.at.least(1); pm.expect(r.by_status["Under Investigation"]).to.be.at.least(1); });'])
    request('Reject analyst report access','reports','GET',P+'/reports/summary',403,role='analyst')
    request('Reject employee report access','reports','GET',P+'/reports/activity',403,role='employee')
    pre=[
        'if (!pm.environment.get("run_id")) pm.environment.set("run_id", Date.now().toString());',
        'if (!pm.environment.get("event_time")) pm.environment.set("event_time", new Date().toISOString());',
        'if (!pm.environment.get("hash_indicator")) pm.environment.set("hash_indicator", pm.variables.replaceIn("{{$randomUUID}}").replace(/-/g,""));',
        'if (!pm.environment.get("ip_indicator")) pm.environment.set("ip_indicator", "2001:db8:"+pm.environment.get("hash_indicator").substring(0,24).match(/.{1,4}/g).join(":"));',
    ]
    collection={'info':{'name':'Tamer Lammam — Threats Audit Reports','schema':'https://schema.getpostman.com/json/collection/v2.1.0/collection.json',
                       'description':'AI-assisted implementation for student review. Start the full team services, then run requests in order. Requires private demo environment, including service_key. Set a fresh run_id for each run. Creates actual synthetic vulnerabilities through Joe’s API and verifies the successful report.'},
                'variable':[{'key':key+'_url','value':f'http://127.0.0.1:{port}'} for key,port in [('users',8001),('assets',8002),('incidents',8003),('threats',8004),('logs',8005),('reports',8006),('vulnerabilities',8007)]],
                'event':[{'listen':'prerequest','script':{'type':'text/javascript','exec':pre}}], 'item':items}
    (ROOT/'postman/Tamer-Lammam.postman_collection.json').write_text(json.dumps(collection,indent=2)+'\n')
    docs=['# API reference (Tamer Lammam)', '', 'Generated from the actual applications. Every protected operation authenticates through Joseph’s identity service. See [implementation and review notes](tamer-implementation.md) for role matrices, fields, decisions, evidence, and remaining integration work.', '']
    for name,app in [('threats',threats_app),('logs',logs_app),('reports',reports_app)]:
        schema=app.openapi()
        (ROOT/f'docs/openapi-tamer-{name}.json').write_text(json.dumps(schema,indent=2)+'\n')
        docs.extend(['## '+name.capitalize(),'',f'Full request and response schemas: [OpenAPI JSON](openapi-tamer-{name}.json).','', '| Method | Endpoint | Purpose |','| --- | --- | --- |'])
        for path,methods in schema['paths'].items():
            for method,operation in methods.items():
                docs.append(f'| {method.upper()} | `{path}` | {operation.get("summary", "")} |')
        docs.append('')
    docs.extend(['## Errors and bodies','', 'Bodies are JSON. Unknown fields, missing required fields, invalid enums, and invalid formats return 422. Errors use `{"status":"error","message":"..."}` with field errors for Pydantic validation. Protected endpoints can return 401; permission violations return 403; missing records return 404; duplicate indicators/retry-key conflicts or referenced deletions return 409; unavailable dependencies return 503. Audit updates return 405 because no update route exists.', '', 'Create/update examples and expected responses are exercised by [the Postman collection](../postman/Tamer-Lammam.postman_collection.json). Full parameter definitions, body fields, response types, pagination constraints, and per-operation error responses are in the linked OpenAPI schemas.'])
    (ROOT/'docs/tamer-api-reference.md').write_text('\n'.join(docs)+'\n')
    print(f'Exported three OpenAPI schemas and a Postman collection with {len(items)} requests.')


if __name__ == '__main__':
    main()

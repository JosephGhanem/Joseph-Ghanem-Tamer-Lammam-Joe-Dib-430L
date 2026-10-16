"""Export documented OpenAPI and a credential-free, executable Postman collection."""
import json
from pathlib import Path
from services.vulnerabilities.main import app as vulnerabilities
from services.notifications.main import app as notifications
from services.playbooks.main import app as playbooks

ROOT = Path(__file__).resolve().parents[1]


def main():
    items = []
    api_docs = ['# API reference (Joe Dib)', '',
                'All routes start with `/Joe-Dib`. Authentication delegates JWT and active-role checks to Joseph’s identity API. '
                'JSON input rejects unknown fields, blank required strings, invalid enums, and explicit null updates. '
                'Errors use `{"status":"error","message":"..."}`; 401 authentication, 403 permission/scope, 404 missing record, '
                '409 relationship/order/lifecycle conflict, 422 validation, 503 unavailable dependency. '
                'Lists use `limit` (1–200, default 50) and `offset` (default 0).', '',
                'OpenAPI JSON files beside this document define every request and response field. '
                'See [implementation notes](joe-implementation.md) for permissions and workflow decisions.', '']

    def add(name, base, method, path, status, role='admin', body=None, save=None, description=None):
        tests = [f'pm.test("HTTP {status}", () => pm.response.to.have.status({status}));']
        if save:
            for variable, field in save.items():
                tests.append(f'if (pm.response.code === {status}) pm.environment.set("{variable}", pm.response.json().{field});')
        req = {'method': method, 'header': [], 'url': '{{' + base + '}}' + path,
               'description': description or name + '. Synthetic local verification; see Joe’s API reference for validation and errors.'}
        if role:
            req['auth'] = {'type': 'bearer', 'bearer': [{'key':'token','value':'{{' + role + '_token}}','type':'string'}]}
        else:
            req['auth'] = {'type': 'noauth'}
        if body is not None:
            req['header'].append({'key':'Content-Type','value':'application/json'})
            req['body'] = {'mode':'raw','raw':json.dumps(body, indent=2),'options':{'raw':{'language':'json'}}}
        items.append({'name':'Joe Dib — ' + name,'request':req,'event':[{'listen':'test','script':{'type':'text/javascript','exec':tests}}]})

    for role in ['admin', 'analyst', 'employee', 'auditor']:
        add('Login ' + role, 'users_url', 'POST', '/Joseph-Ghanem/users/login', 200, None,
            {'identifier':'{{' + role + '_username}}','password':'{{' + role + '_password}}'}, {role + '_token':'access_token'})
    add('Reject incorrect password','users_url','POST','/Joseph-Ghanem/users/login',401,None,
        {'identifier':'{{employee_username}}','password':'Deliberately-Incorrect-123!'})
    add('Create affected asset','assets_url','POST','/Joseph-Ghanem/assets',201,body={
        'name':'Joe Postman synthetic host','asset_type':'Server','ip_address':'192.0.2.77','department':'Lab',
        'owner_id':'{{employee_id}}','criticality':'High'},save={'asset_id':'id'})
    p = '/Joe-Dib'
    v = {'title':'Synthetic scanner finding','description':'Demonstration record, not a real finding.',
         'cve_identifier':'CVE-2026-10001','cvss_score':9.1,'severity':'Critical','asset_id':'{{asset_id}}','discovery_source':'Joe lab scanner'}
    add('Create vulnerability','vulnerabilities_url','POST',p+'/vulnerabilities',201,body=v,save={'vulnerability_id':'id'})
    add('Create second vulnerability','vulnerabilities_url','POST',p+'/vulnerabilities',201,body={**v,'title':'Second synthetic finding','severity':'Low','cvss_score':2.1},save={'second_vulnerability_id':'id'})
    for name,path in [('List vulnerabilities','/vulnerabilities?limit=2'),('Retrieve vulnerability','/vulnerabilities/{{vulnerability_id}}'),
                      ('Search by CVE','/vulnerabilities/search?cve_identifier=CVE-2026-10001'),
                      ('Search by severity and asset','/vulnerabilities/search?severity=Critical&asset_id={{asset_id}}'),
                      ('Search open vulnerabilities','/vulnerabilities/search?status=Open')]:
        add(name,'vulnerabilities_url','GET',p+path,200,'auditor')
    add('Missing vulnerability','vulnerabilities_url','GET',p+'/vulnerabilities/2147483647',404)
    add('Reject employee vulnerability access','vulnerabilities_url','GET',p+'/vulnerabilities',403,'employee')
    add('Reject unauthenticated access','vulnerabilities_url','GET',p+'/vulnerabilities',401,None)
    add('Reject CVSS outside range','vulnerabilities_url','POST',p+'/vulnerabilities',422,body={**v,'cvss_score':11})
    add('Reject skipped vulnerability transition','vulnerabilities_url','PUT',p+'/vulnerabilities/{{vulnerability_id}}',409,body={'status':'Closed'})
    add('Update vulnerability details','vulnerabilities_url','PUT',p+'/vulnerabilities/{{vulnerability_id}}',200,'analyst',{'description':'Reviewed synthetic finding','severity':'High','cvss_score':8.1})
    for status in ['Under Investigation','In Progress','Resolved','Closed']:
        add('Advance vulnerability to '+status,'vulnerabilities_url','PUT',p+'/vulnerabilities/{{vulnerability_id}}',200,'analyst',{'status':status})
    add('Reject analyst vulnerability deletion','vulnerabilities_url','DELETE',p+'/vulnerabilities/{{second_vulnerability_id}}',403,'analyst')
    add('Delete second vulnerability','vulnerabilities_url','DELETE',p+'/vulnerabilities/{{second_vulnerability_id}}',204)
    for kind in ['Security Alert','System Notification','Threat Alert','Vulnerability Alert','Incident Assignment']:
        add('Create '+kind,'notifications_url','POST',p+'/notifications',201,body={
            'user_id':'{{employee_id}}','title':kind+' demonstration','message':'Synthetic local API execution.',
            'notification_type':kind,'severity':'Medium'},save={'notification_id':'id'})
    add('Retrieve user notifications','notifications_url','GET',p+'/notifications/user/{{employee_id}}',200,'employee')
    add('Retrieve notification','notifications_url','GET',p+'/notifications/{{notification_id}}',200,'employee')
    add('Missing notification','notifications_url','GET',p+'/notifications/2147483647',404)
    add('Mark notification read','notifications_url','PUT',p+'/notifications/{{notification_id}}/read',200,'employee')
    add('Repeat mark-read preserves timestamp','notifications_url','PUT',p+'/notifications/{{notification_id}}/read',200,'employee')
    for name,query in [('Search read notifications','status=Read'),('Search type and severity','notification_type=Security%20Alert&severity=Medium'),('Search user','user_id={{employee_id}}')]:
        add(name,'notifications_url','GET',p+'/notifications/search?'+query,200,'auditor')
    add('Reject another user’s notification access','notifications_url','GET',p+'/notifications/{{notification_id}}',403,'analyst')
    add('Reject auditor mark-read','notifications_url','PUT',p+'/notifications/{{notification_id}}/read',403,'auditor')
    add('Reject employee search','notifications_url','GET',p+'/notifications/search',403,'employee')
    add('Reject employee notification deletion','notifications_url','DELETE',p+'/notifications/{{notification_id}}',403,'employee')
    add('Delete notification','notifications_url','DELETE',p+'/notifications/{{notification_id}}',204)
    playbook={'name':'Joe synthetic response','description':'Manual response tracking demonstration','incident_category':'Malware','severity':'High'}
    add('Create playbook','playbooks_url','POST',p+'/playbooks',201,body=playbook,save={'playbook_id':'id'})
    add('Create second playbook','playbooks_url','POST',p+'/playbooks',201,body={**playbook,'name':'Joe secondary procedure'},save={'second_playbook_id':'id'})
    add('List playbooks','playbooks_url','GET',p+'/playbooks?limit=2',200,'auditor')
    add('Missing playbook','playbooks_url','GET',p+'/playbooks/2147483647',404)
    for step in [1,2]:
        add('Add response step '+str(step),'playbooks_url','POST',p+'/playbooks/{{playbook_id}}/actions',201,'analyst',
            {'description':'Synthetic response step '+str(step),'step_number':step,'assigned_user_id':'{{analyst_id}}'}, {'action_'+str(step)+'_id':'id'})
    add('Reject duplicate action step','playbooks_url','POST',p+'/playbooks/{{playbook_id}}/actions',409,body={'description':'Duplicate','step_number':2})
    add('Reject out-of-order execution','playbooks_url','PUT',p+'/actions/{{action_2_id}}/status',409,'analyst',{'status':'In Progress'})
    add('Reject skipped action lifecycle','playbooks_url','PUT',p+'/actions/{{action_1_id}}/status',409,'analyst',{'status':'Completed'})
    for step in [1,2]:
        for status in ['In Progress','Completed']:
            add('Step '+str(step)+' '+status,'playbooks_url','PUT',p+'/actions/{{action_'+str(step)+'_id}}/status',200,'analyst',{'status':status})
    add('Retrieve playbook with history','playbooks_url','GET',p+'/playbooks/{{playbook_id}}',200,'auditor')
    add('Reject employee playbook access','playbooks_url','GET',p+'/playbooks',403,'employee')
    add('Reject analyst playbook deletion','playbooks_url','DELETE',p+'/playbooks/{{second_playbook_id}}',403,'analyst')
    add('Delete second playbook','playbooks_url','DELETE',p+'/playbooks/{{second_playbook_id}}',204)
    add('Generate integrated vulnerability report','reports_url','GET','/Tamer-Lammam/reports/vulnerabilities',200,'auditor')

    collection={'info':{'name':'Joe Dib — Services 7–9','schema':'https://schema.getpostman.com/json/collection/v2.1.0/collection.json',
                        'description':'AI-assisted review draft. Real execution only; credentials supplied in a private environment. Run requests in order. See docs/joe-implementation.md.'}, 'item':items}
    (ROOT/'postman/Joe-Dib.postman_collection.json').write_text(json.dumps(collection,indent=2)+'\n')
    env = [{'key':k+'_url','value':'http://127.0.0.1:'+str(port),'enabled':True} for k,port in [('users',8001),('assets',8002),('vulnerabilities',8007),('notifications',8008),('playbooks',8009),('reports',8006)]]
    for role in ['admin','analyst','employee','auditor']:
        for field in ['username','password','id']:
            env.append({'key':role+'_'+field,'value':'','enabled':True,'type':'secret' if field=='password' else 'default'})
    template={'name':'Joe local template — fill private credentials','values':env,'_postman_variable_scope':'environment'}
    (ROOT/'postman/Joe-Dib.environment.example.json').write_text(json.dumps(template,indent=2)+'\n')
    for name, app in [('vulnerabilities',vulnerabilities),('notifications',notifications),('playbooks',playbooks)]:
        schema=app.openapi()
        (ROOT/f'docs/openapi-joe-{name}.json').write_text(json.dumps(schema,indent=2)+'\n')
        for path, operations in schema['paths'].items():
            if path.endswith('/health'):
                continue
            for method, op in operations.items():
                api_docs.extend([f'## {op["summary"]}', '', f'`{method.upper()} {path}`', ''])
                parameters=op.get('parameters',[])
                if parameters:
                    api_docs.append('Parameters: '+', '.join('`'+p['name']+'` ('+p['in']+')' for p in parameters)+'.')
                    api_docs.append('')
                if 'requestBody' in op:
                    ref=op['requestBody']['content']['application/json']['schema'].get('$ref','').split('/')[-1]
                    model=schema['components']['schemas'][ref]
                    api_docs.extend(['JSON body: '+', '.join('`'+k+'`'+(' (required)' if k in model.get('required',[]) else ' (optional)') for k in model['properties'])+'.',''])
                success=next((code for code in op['responses'] if code.startswith('2')), '200')
                api_docs.extend([f'Success: HTTP {success}. Response schema and field types: [OpenAPI](openapi-joe-{name}.json). '
                                 'Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.',''])
    (ROOT/'docs/joe-api-reference.md').write_text('\n'.join(api_docs))
    print(f'Exported three OpenAPI schemas and {len(items)} Postman requests.')


if __name__ == '__main__':
    main()

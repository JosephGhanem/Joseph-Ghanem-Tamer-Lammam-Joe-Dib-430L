"""Export OpenAPI snapshots and a runnable Postman v2.1 collection."""
import json
from pathlib import Path
from shared.config import PREFIX
from services.users_identity.main import app as users
from services.assets.main import app as assets
from services.incidents.main import app as incidents

ROOT = Path(__file__).resolve().parents[1]


def main():
    for name, app in [('users',users),('assets',assets),('incidents',incidents)]:
        (ROOT / 'docs' / f'openapi-{name}.json').write_text(json.dumps(app.openapi(),indent=2)+'\n')
    folders={name:[] for name in ['Registration and authentication','User administration','Assets','Incidents and permissions']}
    def add(folder, title, service, method, route, expected=200, actor=None, body=None, save=None, initialize=False):
        description=f'{title}. Expected HTTP {expected}. '
        if actor:
            description+=f'Runs as {actor}; credentials and IDs are loaded from your private local environment. '
        description+='Run the collection in order against the local services. Synthetic demo data only.'
        request={'method':method,'header':[],'url':'{{'+service+'_url}}'+PREFIX+route,'description':description}
        if actor:
            request['header'].append({'key':'Authorization','value':'Bearer {{'+actor+'_token}}'})
        if body is not None:
            raw=json.dumps(body,indent=2)
            import re
            raw=re.sub(r'"(\{\{[a-z_]+_id\}\})"',r'\1',raw)
            request['header'].append({'key':'Content-Type','value':'application/json'})
            request['body']={'mode':'raw','raw':raw,'options':{'raw':{'language':'json'}}}
        tests=[f"pm.test('Expected status {expected}', function () {{ pm.response.to.have.status({expected}); }});"]
        if save:
            variable, field=save
            tests.append(f"if (pm.response.code === {expected}) pm.collectionVariables.set('{variable}', pm.response.json().{field});")
        item={'name':title,'request':request,'event':[{'listen':'test','script':{'type':'text/javascript','exec':tests}}]}
        if initialize:
            item['event'].insert(0,{'listen':'prerequest','script':{'type':'text/javascript','exec':["pm.environment.set('run_id', Date.now().toString());"]}})
        folders[folder].append(item)
    A='Registration and authentication';U='User administration';S='Assets';I='Incidents and permissions'
    public={'full_name':'Temporary Demo User','username':'public_{{run_id}}','email':'public_{{run_id}}@example.com','password':'Example-Password123!','department':'Demo'}
    add(A,'Register public employee','users','POST','/users/register',201,body=public,save=('public_user_id','id'),initialize=True)
    add(A,'Reject duplicate username','users','POST','/users/register',409,body=public)
    add(A,'Reject invalid email','users','POST','/users/register',422,body={**public,'email':'invalid-email'})
    add(A,'Reject privileged public registration','users','POST','/users/register',403,body={**public,'role':'Security Administrator'})
    for role in ['admin','analyst','employee','auditor']:
        add(A,'Login '+role,'users','POST','/users/login',body={'identifier':'{{'+role+'_username}}','password':'{{'+role+'_password}}'},save=(role+'_token','access_token'))
    add(A,'Reject wrong password','users','POST','/users/login',401,body={'identifier':'{{admin_username}}','password':'wrong'})
    add(A,'Reject missing token','users','GET','/users',401)
    for role in ['admin','auditor']:
        add(U,'List users as '+role,'users','GET','/users',actor=role)
    add(U,'Get own user profile','users','GET','/users/{{employee_username}}',actor='employee')
    add(U,'Reject access to another profile','users','GET','/users/{{admin_username}}',403,actor='employee')
    add(U,'User not found','users','GET','/users/nonexistent_{{run_id}}',404,actor='admin')
    add(U,'Update own profile','users','PUT','/users/{{employee_id}}',actor='employee',body={'department':'Demo'})
    add(U,'View role and permissions','users','GET','/users/{{analyst_id}}/permissions',actor='auditor')
    managed={**public,'username':'managed_{{run_id}}','email':'managed_{{run_id}}@example.com','role':'Security Analyst'}
    add(U,'Administrator creates analyst','users','POST','/users/register',201,actor='admin',body=managed,save=('managed_id','id'))
    add(U,'Assign auditor role','users','PUT','/users/{{managed_id}}/role',actor='admin',body={'role':'Auditor'})
    add(U,'Remove privileged role','users','DELETE','/users/{{managed_id}}/role',actor='admin')
    for state in ['Inactive','Suspended','Active']:
        add(U,'Set account '+state,'users','PUT','/users/{{managed_id}}/status',actor='admin',body={'account_status':state})
    add(U,'Reject employee user deletion','users','DELETE','/users/{{managed_id}}',403,actor='employee')
    add(U,'Delete managed demo user','users','DELETE','/users/{{managed_id}}',204,actor='admin')
    add(U,'Delete public demo user','users','DELETE','/users/{{public_user_id}}',204,actor='admin')
    asset={'name':'Postman Server {{run_id}}','asset_type':'Server','ip_address':'192.0.2.20','department':'Demo','owner_id':'{{employee_id}}','criticality':'High','status':'Active','location':'Local demo','operating_system':'Linux'}
    add(S,'Reject invalid IP','assets','POST','/assets',422,actor='admin',body={**asset,'ip_address':'999.1.1.1'})
    add(S,'Create asset','assets','POST','/assets',201,actor='admin',body=asset,save=('asset_id','id'))
    add(S,'List assets','assets','GET','/assets',actor='auditor')
    add(S,'Get specific asset','assets','GET','/assets/{{asset_id}}',actor='admin')
    add(S,'Asset not found','assets','GET','/assets/2147483647',404,actor='admin')
    add(S,'Reject employee assets access','assets','GET','/assets',403,actor='employee')
    for key,value in [('name','Postman'),('asset_type','Server'),('ip_address','192.0.2.20'),('department','Demo'),('criticality','High')]:
        add(S,'Search assets by '+key,'assets','GET','/assets/search?'+key+'='+value,actor='auditor')
    add(S,'Update asset status','assets','PUT','/assets/{{asset_id}}',actor='admin',body={'status':'Under Maintenance'})
    add(S,'Reject unauthorized asset deletion','assets','DELETE','/assets/{{asset_id}}',403,actor='analyst')
    add(S,'Create removable asset','assets','POST','/assets',201,actor='admin',body={**asset,'name':'Temporary Postman Asset'},save=('removable_asset_id','id'))
    add(S,'Delete unreferenced asset','assets','DELETE','/assets/{{removable_asset_id}}',204,actor='admin')
    add(S,'Get asset history','assets','GET','/assets/{{asset_id}}/history',actor='admin')
    incident={'title':'Postman incident {{run_id}}','description':'Synthetic local security incident','category':'Unauthorized access','severity':'High','reporter_id':'{{employee_id}}','asset_id':'{{asset_id}}'}
    add(I,'Create incident as reporter','incidents','POST','/incidents',201,actor='employee',body=incident,save=('incident_id','id'))
    add(I,'Reject invalid severity','incidents','POST','/incidents',422,actor='employee',body={**incident,'severity':'Impossible'})
    add(I,'List submitted incidents','incidents','GET','/incidents',actor='employee')
    add(I,'List all incidents','incidents','GET','/incidents',actor='auditor')
    add(I,'Get incident','incidents','GET','/incidents/{{incident_id}}',actor='employee')
    add(I,'Incident not found','incidents','GET','/incidents/2147483647',404,actor='admin')
    add(I,'Reject employee assignment','incidents','PUT','/incidents/{{incident_id}}/assign',403,actor='employee',body={'analyst_id':'{{analyst_id}}'})
    add(I,'Reject nonanalyst assignee','incidents','PUT','/incidents/{{incident_id}}/assign',422,actor='admin',body={'analyst_id':'{{employee_id}}'})
    add(I,'Assign incident','incidents','PUT','/incidents/{{incident_id}}/assign',actor='admin',body={'analyst_id':'{{analyst_id}}'})
    add(I,'List assigned incidents','incidents','GET','/incidents',actor='analyst')
    add(I,'Read related asset','assets','GET','/assets/{{asset_id}}',actor='analyst')
    add(I,'Reject skipped lifecycle step','incidents','PUT','/incidents/{{incident_id}}/status',409,actor='analyst',body={'status':'Closed'})
    add(I,'Reject employee status change','incidents','PUT','/incidents/{{incident_id}}/status',403,actor='employee',body={'status':'Under Investigation'})
    add(I,'Add investigation note','incidents','POST','/incidents/{{incident_id}}/notes',201,actor='analyst',body={'content':'Reviewed synthetic local evidence.'})
    for state in ['Under Investigation','Mitigated','Resolved','Closed']:
        add(I,'Advance to '+state,'incidents','PUT','/incidents/{{incident_id}}/status',actor='analyst',body={'status':state})
    add(I,'Retrieve final incident and notes','incidents','GET','/incidents/{{incident_id}}',actor='employee')
    add(I,'Reject referenced asset deletion','assets','DELETE','/assets/{{asset_id}}',409,actor='admin')
    add(I,'Reject note on closed incident','incidents','POST','/incidents/{{incident_id}}/notes',409,actor='analyst',body={'content':'Should be rejected'})
    collection={'info':{'name':'Joseph Ghanem — Users, Assets, Incidents','description':'Personal group project. Run python -m scripts.seed_demo, import the private _local/postman.environment.json, and start the three services. Run in order. Creates synthetic demo data. No real passwords or tokens are included in this shared collection.','schema':'https://schema.getpostman.com/json/collection/v2.1.0/collection.json'},'variable':[{'key':key+'_url','value':f'http://127.0.0.1:{port}'} for key,port in [('users',8001),('assets',8002),('incidents',8003)]],'item':[{'name':name,'item':items} for name,items in folders.items()]}
    (ROOT/'postman/Joseph-Ghanem.postman_collection.json').write_text(json.dumps(collection,indent=2)+'\n')
    print(f'Exported 3 OpenAPI schemas and {sum(len(items) for items in folders.values())} Postman requests.')


if __name__ == '__main__':
    main()

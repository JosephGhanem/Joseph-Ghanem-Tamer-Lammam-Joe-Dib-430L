from datetime import timedelta
import jwt
import pytest
from sqlalchemy import select
from shared.config import PREFIX, settings
from shared.db import SessionLocal
from shared.models import Asset, AssetHistory, OutboxEvent, User, now
from shared.security import passwords
from tests.conftest import PASSWORD


def h(s, role='admin'):
    return s['headers'][role]


def path(resource):
    return PREFIX+'/'+resource


def registration(**changes):
    return {'full_name':'New Person','username':'newperson','email':'newperson@example.com','password':PASSWORD,'department':'IT', **changes}


def test_registration_hash_uniqueness_and_public_role(system):
    s=system
    response=s['users'].post(path('users/register'),json=registration())
    assert response.status_code==201
    payload=response.json()
    assert 'password' not in payload and 'password_hash' not in payload
    with SessionLocal() as db:
        user=db.scalar(select(User).where(User.username=='newperson'))
        assert user.password_hash!=PASSWORD
        assert passwords.verify(PASSWORD,user.password_hash)
    assert s['users'].post(path('users/register'),json=registration(username='NEWPERSON')).status_code==409
    assert s['users'].post(path('users/register'),json=registration(username='newother')).status_code==409
    assert s['users'].post(path('users/register'),json=registration(username='privileged',email='privileged@example.com',role='Security Administrator')).status_code==403


@pytest.mark.parametrize('change',[{'email':'bad'}, {'password':'weak'}, {'full_name':'   '}, {'username':'bad@name'}, {'unexpected':'field'}])
def test_registration_validation(system,change):
    response=system['users'].post(path('users/register'),json=registration(**change))
    assert response.status_code==422
    assert PASSWORD not in response.text


def test_login_username_email_and_failure(system):
    s=system
    for identifier in ['admin','ADMIN@EXAMPLE.COM']:
        response=s['users'].post(path('users/login'),json={'identifier':identifier,'password':PASSWORD})
        assert response.status_code==200
        assert response.json()['token_type']=='bearer'
    for identifier in ['admin','unknown']:
        assert s['users'].post(path('users/login'),json={'identifier':identifier,'password':'wrong'}).status_code==401
    with SessionLocal() as db:
        assert db.get(User,s['ids']['admin']).last_login_at is not None


@pytest.mark.parametrize('state',['Inactive','Suspended'])
def test_account_state_revokes_existing_token(system,state):
    s=system;uid=s['ids']['employee']
    assert s['users'].put(path(f'users/{uid}/status'),headers=h(s),json={'account_status':state}).status_code==200
    assert s['users'].post(path('users/login'),json={'identifier':'employee','password':PASSWORD}).status_code==401
    assert s['incidents'].get(path('incidents'),headers=h(s,'employee')).status_code==401


def test_profile_roles_last_admin_and_deletion(system):
    s=system;uid=s['ids']['employee']
    assert s['users'].put(path(f'users/{uid}'),headers=h(s,'employee'),json={'department':'Engineering'}).status_code==200
    assert s['users'].put(path(f'users/{s["ids"]["otheremployee"]}'),headers=h(s,'employee'),json={'department':'X'}).status_code==403
    assert s['users'].get(path('users/employee'),headers=h(s,'employee')).status_code==200
    assert s['users'].get(path('users/admin'),headers=h(s,'employee')).status_code==403
    assert s['users'].get(path('users/missing'),headers=h(s)).status_code==404
    assert s['users'].get(path('users'),headers=h(s,'analyst')).status_code==403
    assert s['users'].get(path('users'),headers=h(s,'auditor')).status_code==200
    assert s['users'].put(path(f'users/{s["ids"]["admin"]}/status'),headers=h(s),json={'account_status':'Inactive'}).status_code==409
    assert s['users'].delete(path(f'users/{s["ids"]["admin"]}'),headers=h(s)).status_code==409
    assert s['users'].put(path(f'users/{uid}/role'),headers=h(s),json={'role':'Security Analyst'}).status_code==200
    assert s['users'].get(path('users/employee'),headers=h(s,'employee')).status_code==403
    assert s['users'].delete(path(f'users/{uid}/role'),headers=h(s)).json()['role']=='Regular Employee/User'
    assert s['users'].delete(path(f'users/{uid}'),headers=h(s,'employee')).status_code==403
    assert s['users'].delete(path(f'users/{uid}'),headers=h(s)).status_code==204


def test_authorized_admin_registration(system):
    s=system
    response=s['users'].post(path('users/register'),headers=h(s),json=registration(role='Security Analyst'))
    assert response.status_code==201 and response.json()['role']=='Security Analyst'


def test_missing_bad_and_expired_tokens(system):
    s=system
    for headers in [{},{'Authorization':'Bearer invalid'},{'Authorization':'Basic xyz'}]:
        response=s['users'].get(path('users'),headers=headers)
        assert response.status_code==401 and response.json()['status']=='error'
    cfg=settings()
    expired=jwt.encode({'sub':'1','iat':now()-timedelta(hours=2),'exp':now()-timedelta(hours=1),'iss':cfg.jwt_issuer,'aud':cfg.jwt_audience},cfg.jwt_secret,algorithm='HS256')
    assert s['users'].get(path('users'),headers={'Authorization':'Bearer '+expired}).status_code==401
    assert s['users'].get(path('internal/users/1')).status_code==401
    assert s['users'].get(path('internal/identity'),headers={'X-Service-Key':cfg.service_secret}).status_code==401


@pytest.mark.parametrize('field,value',[('ip_address','999.1.1.1'),('criticality','Urgent'),('status','Deleted'),('asset_type','Unknown')])
def test_asset_validation(system,field,value):
    s=system
    body={'name':'Server','asset_type':'Server','ip_address':'10.0.0.1','department':'IT','owner_id':s['ids']['employee'],'criticality':'High',field:value}
    assert s['assets'].post(path('assets'),headers=h(s),json=body).status_code==422


def test_asset_search_history_and_scopes(prepared):
    s=prepared;aid=s['asset']['id'];iid=s['incident']['id']
    for params in [{'name':'Server'},{'asset_type':'Server'},{'ip_address':'10.0.0.10'},{'department':'IT'},{'criticality':'High'}]:
        response=s['assets'].get(path('assets/search'),headers=h(s,'auditor'),params=params)
        assert response.status_code==200 and len(response.json())==1
    assert s['assets'].get(path('assets/search'),headers=h(s),params={'name':"%' OR 1=1 --"}).json()==[]
    assert s['assets'].get(path('assets/search'),headers=h(s),params={'ip_address':'bad'}).status_code==422
    assert s['assets'].get(path('assets/search'),headers=h(s),params={'ip_address':''}).status_code==422
    assert s['assets'].get(path('assets/search'),headers=h(s,'analyst')).json()==[]
    assert s['assets'].get(path(f'assets/{aid}'),headers=h(s,'analyst')).status_code==403
    assert s['assets'].get(path(f'assets/{aid}'),headers=h(s,'employee')).status_code==403
    assert s['incidents'].put(path(f'incidents/{iid}/assign'),headers=h(s),json={'analyst_id':s['ids']['analyst']}).status_code==200
    assert s['assets'].get(path(f'assets/{aid}'),headers=h(s,'analyst')).status_code==200
    assert len(s['assets'].get(path('assets/search'),headers=h(s,'analyst')).json())==1
    assert s['assets'].get(path(f'assets/{aid}'),headers=h(s,'otheranalyst')).status_code==403
    assert s['assets'].put(path(f'assets/{aid}'),headers=h(s),json={'status':'Under Maintenance'}).status_code==200
    history=s['assets'].get(path(f'assets/{aid}/history'),headers=h(s)).json()
    assert [item['action'] for item in history]==['created','updated']
    assert s['assets'].put(path(f'assets/{aid}'),headers=h(s,'auditor'),json={'name':'X'}).status_code==403
    assert s['assets'].get(path('assets/999999'),headers=h(s)).status_code==404


def test_fk_deletion_and_audit(prepared):
    s=prepared;aid=s['asset']['id'];uid=s['ids']['employee']
    assert s['assets'].delete(path(f'assets/{aid}'),headers=h(s,'analyst')).status_code==403
    assert s['assets'].delete(path(f'assets/{aid}'),headers=h(s)).status_code==409
    assert s['users'].delete(path(f'users/{uid}'),headers=h(s)).status_code==409
    with SessionLocal() as db:
        assert db.scalar(select(OutboxEvent).where(OutboxEvent.payload['action'].as_string()=='permission_denied')) is not None


def test_delete_unused_asset_preserves_history(system):
    s=system
    response=s['assets'].post(path('assets'),headers=h(s),json={'name':'Temporary','asset_type':'Cloud Resource','ip_address':'2001:db8::1','department':'IT','owner_id':s['ids']['admin'],'criticality':'Low'})
    aid=response.json()['id']
    assert s['assets'].delete(path(f'assets/{aid}'),headers=h(s)).status_code==204
    assert len(s['assets'].get(path(f'assets/{aid}/history'),headers=h(s)).json())==2


def test_incident_assignment_lifecycle_and_notes(prepared):
    s=prepared;iid=s['incident']['id'];base=path(f'incidents/{iid}')
    assert s['incidents'].put(base+'/assign',headers=h(s,'employee'),json={'analyst_id':s['ids']['analyst']}).status_code==403
    assert s['incidents'].put(base+'/assign',headers=h(s),json={'analyst_id':s['ids']['employee']}).status_code==422
    assert s['incidents'].put(base+'/status',headers=h(s),json={'status':'Under Investigation'}).status_code==409
    assert s['incidents'].put(base+'/assign',headers=h(s),json={'analyst_id':s['ids']['analyst']}).status_code==200
    assert s['incidents'].put(base+'/assign',headers=h(s),json={'analyst_id':s['ids']['analyst']}).status_code==200
    assert s['incidents'].put(base+'/status',headers=h(s,'analyst'),json={'status':'Closed'}).status_code==409
    assert s['incidents'].put(base+'/status',headers=h(s,'otheranalyst'),json={'status':'Under Investigation'}).status_code==403
    assert s['incidents'].post(base+'/notes',headers=h(s,'analyst'),json={'content':'Reviewed authentication logs'}).status_code==201
    assert len(s['incidents'].get(base,headers=h(s,'analyst')).json()['notes'])==1
    for status in ['Under Investigation','Mitigated','Resolved','Closed']:
        response=s['incidents'].put(base+'/status',headers=h(s,'analyst'),json={'status':status})
        assert response.status_code==200,response.text
    assert response.json()['resolved_at'] is not None
    assert s['incidents'].put(base+'/status',headers=h(s),json={'status':'Open'}).status_code==409
    assert s['incidents'].post(base+'/notes',headers=h(s,'analyst'),json={'content':'Too late'}).status_code==409
    with SessionLocal() as db:
        events=db.scalars(select(OutboxEvent).where(OutboxEvent.target=='notification')).all()
        assert len(events)==1
        assert events[0].payload['user_id']==s['ids']['analyst']
        assert events[0].delivered_at is None


def test_incident_ownership_and_filtering(prepared):
    s=prepared;url=path(f'incidents/{s["incident"]["id"]}')
    assert len(s['incidents'].get(path('incidents'),headers=h(s,'employee')).json())==1
    assert s['incidents'].get(path('incidents'),headers=h(s,'otheremployee')).json()==[]
    assert s['incidents'].get(url,headers=h(s,'otheremployee')).status_code==403
    assert s['incidents'].get(url,headers=h(s,'auditor')).status_code==200
    assert s['incidents'].get(url,headers=h(s,'analyst')).status_code==403
    assert s['incidents'].get(path('incidents/99999'),headers=h(s)).status_code==404
    assert s['incidents'].put(url+'/status',headers=h(s,'employee'),json={'status':'Under Investigation'}).status_code==403
    body={'title':'X','description':'Y','category':'Z','severity':'High','reporter_id':s['ids']['otheremployee'],'asset_id':s['asset']['id']}
    assert s['incidents'].post(path('incidents'),headers=h(s,'employee'),json=body).status_code==403
    assert s['incidents'].post(path('incidents'),headers=h(s),json={**body,'severity':'Impossible'}).status_code==422
    assert s['incidents'].post(path('incidents'),headers=h(s),json={**body,'asset_id':99999}).status_code==404


def test_patch_rejects_null_empty_and_secret_field(system):
    s=system;url=path(f'users/{s["ids"]["employee"]}')
    for body in [{},{'department':None},{'password_hash':'x'}]:
        assert s['users'].put(url,headers=h(s),json=body).status_code==422


def test_health_and_openapi(system):
    for name in ['users','assets','incidents']:
        client=system[name]
        assert client.get(path('health')).status_code==200
        schema=client.get(path('openapi.json')).json()
        assert all(key.startswith(PREFIX) for key in schema['paths'])
        assert not any('/internal/' in key for key in schema['paths'])


def test_permissions_and_role_revocation(system):
    s=system;uid=s['ids']['analyst']
    response=s['users'].get(path(f'users/{uid}/permissions'),headers=h(s,'auditor'))
    assert response.status_code==200 and 'incidents:read_assigned' in response.json()['permissions']
    assert s['users'].get(path(f'users/{uid}/permissions'),headers=h(s,'analyst')).status_code==403
    assert s['users'].put(path(f'users/{uid}/role'),headers=h(s),json={'role':'Auditor'}).status_code==200
    # Existing token uses current role from identity service, without waiting for expiry.
    assert s['users'].get(path('users'),headers=h(s,'analyst')).status_code==200


@pytest.mark.parametrize('claim,value',[('aud','other-audience'),('iss','other-issuer')])
def test_jwt_claim_validation(system,claim,value):
    s=system;cfg=settings()
    claims={'sub':str(s['ids']['admin']),'iat':now(),'exp':now()+timedelta(minutes=1),'iss':cfg.jwt_issuer,'aud':cfg.jwt_audience,claim:value}
    token=jwt.encode(claims,cfg.jwt_secret,algorithm='HS256')
    assert s['users'].get(path('users'),headers={'Authorization':'Bearer '+token}).status_code==401

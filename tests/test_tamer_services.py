"""Behavior and integration checks; run with scripts.run_tests, never the dev DB."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import httpx
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError

from services.audit_logging.main import app as logs_app
from services.audit_logging.models import AuditLog, AuditReceipt
from services.security_reports import data as report_data
from services.security_reports.main import app as reports_app
from services.security_reports.resilience import Circuit
from services.threat_intelligence.main import app as threats_app
from services.threat_intelligence.models import Threat
from services.vulnerabilities.main import app as vulnerabilities_app
from shared.config import settings
from shared.db import SessionLocal, get_db
from shared.models import OutboxEvent, User

P = '/Tamer-Lammam'
THREAT = {'threat_type': 'Domain', 'threat_value': 'EXAMPLE.COM.', 'description': 'Synthetic test indicator', 'severity': 'High', 'source': 'Test lab'}


@pytest.fixture
def tamer(system):
    report_data._circuit.cache_clear()
    report_data._report_cache.cache_clear()
    with TestClient(threats_app) as threats, TestClient(logs_app) as logs, TestClient(reports_app) as reports, TestClient(vulnerabilities_app) as vulnerabilities:
        yield {**system, 'threats': threats, 'logs': logs, 'reports': reports, 'vulnerabilities': vulnerabilities}


def event(s, action='login_failed'):
    return {'user_id': s['ids']['employee'], 'action': action, 'description': 'Synthetic test event',
            'severity': 'Warning', 'related_service': 'users', 'timestamp': '2026-10-16T10:00:00+00:00'}


def ingest(s, key='test-event-1', body=None):
    return s['logs'].post(P+'/logs', json=body or event(s),
                          headers={'X-Service-Key': settings().service_secret, 'Idempotency-Key': key})


@pytest.mark.parametrize('role,create_status,search_status', [('admin',201,200),('analyst',403,200),('auditor',403,403),('employee',403,403)])
def test_threat_role_matrix(tamer,role,create_status,search_status):
    s=tamer
    assert s['threats'].post(P+'/threats',json=THREAT,headers=s['headers'][role]).status_code==create_status
    assert s['threats'].get(P+'/threats/search',headers=s['headers'][role]).status_code==search_status
    expected=403 if role=='employee' else 200
    assert s['threats'].get(P+'/threats',headers=s['headers'][role]).status_code==expected
    assert s['threats'].get(P+'/threats/999999',headers=s['headers'][role]).status_code==(403 if role=='employee' else 404)


@pytest.mark.parametrize('kind,value,expected',[
    ('IP Address','2001:0db8::1','2001:db8::1'),('Domain','ExAmPlE.COM.','example.com'),
    ('Domain','bücher.example','xn--bcher-kva.example'),('File Hash','A'*32,'a'*32),
    ('File Hash','B'*40,'b'*40),('File Hash','C'*64,'c'*64),
    ('Malware Signature','lab-signature','lab-signature'),('Other indicators','lab-indicator','lab-indicator')])
def test_type_specific_normalization(tamer,kind,value,expected):
    response=tamer['threats'].post(P+'/threats',headers=tamer['headers']['admin'],json={**THREAT,'threat_type':kind,'threat_value':value})
    assert response.status_code==201,response.text
    assert response.json()['threat_value']==expected


@pytest.mark.parametrize('body',[
    {**THREAT,'threat_type':'IP Address','threat_value':'999.1.1.1'},
    {**THREAT,'threat_type':'IP Address','threat_value':'fe80::1%en0'},
    {**THREAT,'threat_value':'https://example.com/a'}, {**THREAT,'threat_value':'192.0.2.1'},
    {**THREAT,'threat_value':'a..example'}, {**THREAT,'threat_type':'File Hash','threat_value':'g'*64},
    {**THREAT,'threat_type':'File Hash','threat_value':'a'*31}, {**THREAT,'severity':'Urgent'},
    {**THREAT,'source':'   '}, {**THREAT,'description':''}, {**THREAT,'unexpected':True}, {}])
def test_invalid_threat_input(tamer,body):
    response=tamer['threats'].post(P+'/threats',headers=tamer['headers']['admin'],json=body)
    assert response.status_code==400,response.text


def test_threat_crud_uniqueness_filters_and_audit(tamer):
    s=tamer; client=s['threats']; headers=s['headers']['admin']
    created=client.post(P+'/threats',headers=headers,json=THREAT)
    assert created.status_code==201
    record=created.json(); route=P+'/threats/'+str(record['id'])
    assert client.post(P+'/threats',headers=headers,json={**THREAT,'threat_value':'example.com'}).status_code==409
    assert client.post(P+'/threats',headers=headers,json={**THREAT,'threat_type':'Other indicators'}).status_code==201
    assert client.get(P+'/threats/search',headers=headers,params={'threat_type':'Domain','threat_value':'EXAMPLE.COM.','severity':'High','source':'lab'}).json()==[record]
    assert client.get(P+'/threats/search',headers=headers,params={'source':"%' OR 1=1 --"}).json()==[]
    assert len(client.get(P+'/threats',headers=headers,params={'limit':1,'offset':1}).json())==1
    for body in [{}, {'severity':None}, {'threat_value':'different.example'}]:
        assert client.put(route,headers=headers,json=body).status_code==400
    assert client.put(route,headers=s['headers']['analyst'],json={'severity':'Low'}).status_code==403
    updated=client.put(route,headers=headers,json={'severity':'Critical','description':'Updated','source':'Reviewed'})
    assert updated.status_code==200 and updated.json()['severity']=='Critical'
    assert client.delete(route,headers=s['headers']['auditor']).status_code==403
    assert client.delete(route,headers=headers).status_code==204
    assert client.get(route,headers=headers).status_code==404
    with SessionLocal() as db:
        actions=[e.payload['action'] for e in db.scalars(select(OutboxEvent).where(OutboxEvent.target == 'audit')).all()]
        assert {'threat_created','threat_updated','threat_deleted','permission_denied'}.issubset(actions)


def test_concurrent_duplicate_indicator(tamer):
    def create(_):
        return tamer['threats'].post(P+'/threats',json=THREAT,headers=tamer['headers']['admin']).status_code
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(create,range(2)))==[201,409]
    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(Threat))==1


def test_missing_invalid_and_suspended_authentication(tamer):
    s=tamer
    for headers in [{},{'Authorization':'Bearer invalid'}]:
        assert s['threats'].get(P+'/threats',headers=headers).status_code==401
    with SessionLocal() as db:
        db.get(User,s['ids']['admin']).account_status='Suspended'; db.commit()
    assert s['threats'].get(P+'/threats',headers=s['headers']['admin']).status_code==401
    with SessionLocal() as db:
        assert any(e.payload['action']=='authentication_rejected' for e in db.scalars(select(OutboxEvent)))


def test_authentication_logging_outage_has_safe_error(tamer,monkeypatch):
    from sqlalchemy.exc import SQLAlchemyError
    from shared import errors
    def unavailable():
        raise SQLAlchemyError('Private database connection detail')
    monkeypatch.setattr(errors,'audit_session',unavailable)
    response=tamer['threats'].get(P+'/threats')
    assert response.status_code==503
    assert response.json()=={'status':'error','message':'Security logging is unavailable'}


def test_log_retry_conflict_and_deleted_receipt(tamer):
    s=tamer; first=ingest(s)
    assert first.status_code==201,first.text
    log_id=first.json()['id']
    replay=ingest(s)
    assert replay.status_code==200 and replay.json()==first.json()
    assert ingest(s,body=event(s,'different_action')).status_code==409
    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(AuditLog))==1
    assert s['logs'].delete(P+f'/logs/{log_id}',headers=s['headers']['admin']).status_code==204
    replay=ingest(s)
    assert replay.status_code==200 and replay.json()=={'status':'already_processed','log_id':log_id,'deleted':True}
    with SessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(AuditLog))==0
        assert db.scalar(select(func.count()).select_from(AuditReceipt))==1


def test_concurrent_audit_delivery(tamer):
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses=list(pool.map(lambda _: ingest(tamer),range(2)))
    assert sorted(r.status_code for r in responses)==[200,201]
    assert responses[0].json()['id']==responses[1].json()['id']


def test_automatic_event_contract_preserves_empty_description(tamer):
    from shared.events import audit
    with SessionLocal() as db:
        audit(db,'users','login_succeeded',tamer['ids']['employee'])
        db.commit()
        outbox=db.scalar(select(OutboxEvent).where(OutboxEvent.source_service=='users'))
        payload=outbox.payload
    result=ingest(tamer,'original-outbox-event',payload)
    assert result.status_code==201,result.text
    assert result.json()['description']==''
    spaced=ingest(tamer,'original-spaces',{**payload,'description':'  Preserve original spacing.  '})
    assert spaced.status_code==201 and spaced.json()['description']=='  Preserve original spacing.  '


def test_queued_event_preserves_deleted_actor(tamer):
    s=tamer; user_id=s['ids']['otheremployee']
    with SessionLocal() as db:
        db.delete(db.get(User,user_id)); db.commit()
    result=ingest(s,'delayed-event',{**event(s),'user_id':user_id})
    assert result.status_code==201,result.text
    assert result.json()['user_id'] is None and result.json()['original_user_id']==user_id
    history=s['logs'].get(P+f'/logs/user/{user_id}',headers=s['headers']['auditor'])
    assert history.status_code==200 and history.json()==[result.json()]


@pytest.mark.parametrize('role,expected,forbidden',[
    ('admin','reports:generate',None),('analyst','logs:search','reports:generate'),
    ('auditor','reports:generate','threats:search'),('employee','incidents:create_own','reports:generate')])
def test_identity_permission_metadata_includes_tamer_services(tamer,role,expected,forbidden):
    s=tamer
    response=s['users'].get(f"/Joseph-Ghanem/users/{s['ids'][role]}/permissions",headers=s['headers']['auditor'])
    assert response.status_code==200
    assert expected in response.json()['permissions']
    if forbidden:
        assert forbidden not in response.json()['permissions']


def test_audit_database_immutability_and_actor_preservation(tamer):
    record=ingest(tamer).json()
    with SessionLocal() as db:
        with pytest.raises(IntegrityError):
            db.execute(text('UPDATE logs SET description=:value WHERE id=:id'),{'value':'tampered','id':record['id']})
        db.rollback()
        assert db.get(AuditLog,record['id']).description=='Synthetic test event'
        db.delete(db.get(User,tamer['ids']['employee']))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()
    assert tamer['logs'].put(P+f"/logs/{record['id']}",headers=tamer['headers']['admin'],json={'description':'tampered'}).status_code==405


@pytest.mark.parametrize('role,listing,searching,user_logs', [('admin',200,200,200),('auditor',200,200,200),('analyst',403,200,403),('employee',403,403,403)])
def test_log_role_matrix(tamer,role,listing,searching,user_logs):
    s=tamer; log=ingest(s).json(); h=s['headers'][role]
    assert s['logs'].get(P+'/logs',headers=h).status_code==listing
    assert s['logs'].get(P+'/logs/search',headers=h).status_code==searching
    assert s['logs'].get(P+f"/logs/user/{s['ids']['employee']}",headers=h).status_code==user_logs
    assert s['logs'].get(P+f"/logs/{log['id']}",headers=h).status_code==(403 if role=='employee' else 200)
    assert s['logs'].delete(P+f"/logs/{log['id']}",headers=h).status_code==(204 if role=='admin' else 403)


def test_log_filters_empty_unknown_actor_and_creation_rules(tamer):
    s=tamer; log=ingest(s).json(); h=s['headers']['auditor']
    params={'user_id':s['ids']['employee'],'date':'2026-10-16','action':'login_failed','severity':'Warning','related_service':'users'}
    assert s['logs'].get(P+'/logs/search',headers=h,params=params).json()==[log]
    assert s['logs'].get(P+'/logs/search',headers=h,params={**params,'date':'2026-10-17'}).json()==[]
    assert s['logs'].get(P+f"/logs/user/{s['ids']['otheremployee']}",headers=h).json()==[]
    assert s['logs'].get(P+'/logs/user/999999',headers=h).status_code==404
    assert s['logs'].get(P+'/logs/999999',headers=h).status_code==404
    unknown=ingest(s,'unknown',{**event(s),'user_id':None})
    assert unknown.status_code==201 and unknown.json()['user_id'] is None
    for headers,status in [({'X-Service-Key':'invalid','Idempotency-Key':'x'},401),({'X-Service-Key':settings().service_secret},400),(s['headers']['analyst'],403)]:
        assert s['logs'].post(P+'/logs',headers=headers,json=event(s)).status_code==status
    body={key:value for key,value in event(s).items() if key!='timestamp'}
    assert s['logs'].post(P+'/logs',headers=s['headers']['admin'],json=body).status_code==201
    assert s['logs'].post(P+'/logs',headers=s['headers']['admin'],json=event(s)).status_code==400
    assert ingest(s,'invalid-time',{**event(s),'timestamp':'2026-10-16T12:00:00'}).status_code==400


@pytest.fixture
def report_transport(tamer,monkeypatch):
    s=tamer; cfg=settings(); report_cfg=report_data.report_settings()
    mapping={cfg.users_url:s['users'],cfg.assets_url:s['assets'],cfg.incidents_url:s['incidents'],report_cfg.threats_url:s['threats'],report_cfg.logs_url:s['logs'],report_cfg.vulnerabilities_url:s['vulnerabilities']}
    original=httpx.Client
    def handler(request):
        base=str(request.url).split(request.url.path)[0]
        if base not in mapping:
            return httpx.Response(503)
        result=mapping[base].get(request.url.path,params=dict(request.url.params),headers=dict(request.headers))
        return httpx.Response(result.status_code,json=result.json())
    monkeypatch.setattr(httpx,'Client',lambda **kw: original(transport=httpx.MockTransport(handler),**kw))
    return s


def test_reports_aggregate_actual_service_responses(report_transport):
    s=report_transport; admin=s['headers']['admin']; auditor=s['headers']['auditor']
    s['threats'].post(P+'/threats',headers=admin,json={**THREAT,'severity':'Critical'})
    ingest(s,'failed'); ingest(s,'success',event(s,'login_succeeded'))
    asset=s['assets'].post('/Joseph-Ghanem/assets',headers=admin,json={'name':'Critical server','asset_type':'Server','ip_address':'192.0.2.5','department':'IT','owner_id':s['ids']['employee'],'criticality':'Critical'}).json()
    s['incidents'].post('/Joseph-Ghanem/incidents',headers=admin,json={'title':'Test','description':'Test incident','category':'Test','severity':'High','reporter_id':s['ids']['admin'],'asset_id':asset['id']})
    expected={
        'assets':{'total_assets':1,'critical_assets':1,'by_type':{'Server':1}},
        'incidents':{'total_incidents':1,'by_severity':{'High':1},'by_status':{'Open':1}},
    }
    for name,fields in expected.items():
        response=s['reports'].get(P+'/reports/'+name,headers=auditor)
        assert response.status_code==200,response.text
        assert {key:response.json()[key] for key in fields}==fields
    threats=s['reports'].get(P+'/reports/threats',headers=auditor).json()
    assert threats['total_threats']==1 and threats['by_type']=={'Domain':1}
    summary=s['reports'].get(P+'/reports/summary',headers=auditor)
    assert summary.status_code==200,summary.text
    assert summary.json()['users']==6 and summary.json()['critical_threats']==1 and summary.json()['open_incidents']==1
    activity=s['reports'].get(P+'/reports/activity',headers=auditor).json()
    assert activity['total_activities']==2 and activity['login_attempts']==2 and activity['failed_login_attempts']==1


@pytest.mark.parametrize('role',['admin','auditor'])
def test_vulnerability_report_uses_joe_service_records(report_transport,role):
    s=report_transport; admin=s['headers']['admin']
    asset=s['assets'].post('/Joseph-Ghanem/assets',headers=admin,json={'name':'Report source','asset_type':'Server',
        'ip_address':'192.0.2.70','department':'Lab','owner_id':s['ids']['employee'],'criticality':'High'}).json()
    body={'title':'Synthetic finding','description':'Integration test','cve_identifier':'CVE-2026-10001',
          'cvss_score':9.5,'severity':'Critical','asset_id':asset['id'],'discovery_source':'Test lab'}
    first=s['vulnerabilities'].post('/Joe-Dib/vulnerabilities',headers=admin,json=body)
    second=s['vulnerabilities'].post('/Joe-Dib/vulnerabilities',headers=admin,json={**body,'severity':'Medium','cvss_score':5.0})
    assert first.status_code==201 and second.status_code==201
    changed=s['vulnerabilities'].put('/Joe-Dib/vulnerabilities/'+str(second.json()['id']),headers=admin,json={'status':'Under Investigation'})
    assert changed.status_code==200
    response=s['reports'].get(P+'/reports/vulnerabilities',headers=s['headers'][role])
    assert response.status_code==200,response.text
    result=response.json()
    assert result['total_vulnerabilities']==2 and result['critical_vulnerabilities']==1
    assert result['by_severity']=={'Critical':1,'Medium':1}
    assert result['by_status']=={'Open':1,'Under Investigation':1}


@pytest.mark.parametrize('name',['summary','incidents','assets','threats','vulnerabilities','activity'])
@pytest.mark.parametrize('role',['analyst','employee'])
def test_reports_deny_unprivileged_roles(tamer,name,role):
    assert tamer['reports'].get(P+'/reports/'+name,headers=tamer['headers'][role]).status_code==403


def test_vulnerability_contract_and_unavailable_source(tamer,monkeypatch):
    s=tamer; cfg=report_data.report_settings(); original=httpx.Client
    monkeypatch.setattr(cfg,'vulnerabilities_url','')
    assert s['reports'].get(P+'/reports/vulnerabilities',headers=s['headers']['admin']).status_code==503
    monkeypatch.setattr(cfg,'vulnerabilities_url','http://vulnerabilities')
    monkeypatch.setattr(cfg,'vulnerabilities_path','/Joe-Dib/vulnerabilities')
    rows=[{'id':1,'severity':'Critical','status':'Open'},{'id':2,'severity':'High','status':'Resolved'}]
    monkeypatch.setattr(httpx,'Client',lambda **kw: original(transport=httpx.MockTransport(lambda request:httpx.Response(200,json=rows)),**kw))
    response=s['reports'].get(P+'/reports/vulnerabilities',headers=s['headers']['auditor'])
    assert response.status_code==200,response.text
    assert response.json()['critical_vulnerabilities']==1 and response.json()['total_vulnerabilities']==2


@pytest.mark.parametrize('mode',['pagination','repeated','invalid','outage','forbidden'])
def test_report_pagination_and_source_failures(tamer,monkeypatch,mode):
    original=httpx.Client; calls=[]
    def handler(request):
        offset=int(request.url.params['offset']); calls.append(offset)
        if mode=='outage':
            raise httpx.ConnectError('offline',request=request)
        if mode=='forbidden':
            return httpx.Response(403)
        if mode=='invalid':
            return httpx.Response(200,json={'items':[]})
        rows=[{'id':i+1,'criticality':'Low','asset_type':'Server'} for i in range(200)]
        if offset and mode=='pagination':
            rows=[{'id':201,'criticality':'Critical','asset_type':'Database'}]
        return httpx.Response(200,json=rows)
    monkeypatch.setattr(httpx,'Client',lambda **kw: original(transport=httpx.MockTransport(handler),**kw))
    response=tamer['reports'].get(P+'/reports/assets',headers=tamer['headers']['admin'])
    assert response.status_code==(200 if mode=='pagination' else 503),response.text
    if mode=='pagination':
        assert response.json()['total_assets']==201 and calls==[0,200]


def test_threat_and_report_severity_trend_uses_utc_half_open_range(report_transport):
    s = report_transport
    with SessionLocal.begin() as db:
        for number, stamp, severity in [
            (1, '2026-10-15T23:59:59+00:00', 'Critical'),
            (2, '2026-10-16T01:30:00+02:00', 'High'),
            (3, '2026-10-16T00:00:00+00:00', 'High'),
            (4, '2026-10-16T23:59:59+00:00', 'High'),
            (5, '2026-10-17T00:00:00+00:00', 'Critical'),
        ]:
            db.add(Threat(threat_type='Domain', threat_value=f'test{number}.example',
                          severity=severity, description='Fixture', source='Fixture',
                          date_added=datetime.fromisoformat(stamp)))
    params = {'start': '2026-10-16', 'end': '2026-10-17'}
    for name, path in [('threats', '/threats/analytics/severity-trend'),
                       ('reports', '/reports/analytics/threat-severity-trend')]:
        ok = s[name].get(P + path, headers=s['headers']['auditor'], params=params)
        assert ok.status_code == 200, ok.text
        assert ok.json() == {**params, 'total': 2, 'counts': [
            {'day': params['start'], 'severity': 'High', 'count': 2},
        ]}
        empty = s[name].get(P + path, headers=s['headers']['admin'],
                            params={'start': '2026-10-18', 'end': '2026-10-19'})
        assert empty.json()['counts'] == []
        for invalid in [{**params, 'end': params['start']}, {**params, 'start': 'bad'},
                        {**params, 'end': '2028-01-01'}]:
            assert s[name].get(P + path, headers=s['headers']['admin'], params=invalid).status_code == 400
        assert s[name].get(P + path, headers=s['headers']['employee'], params=params).status_code == 403


def test_report_cache_expires_and_invalidates_after_committed_changes(report_transport, monkeypatch):
    s = report_transport
    ttl = report_data.report_settings().report_cache_ttl
    now = [100]
    monkeypatch.setattr(report_data.report_cache(ttl), 'clock', lambda: now[0])

    def report(headers, expected, total):
        response = s['reports'].get(P + '/reports/threats', headers=headers)
        assert response.status_code == 200, response.text
        assert response.headers['X-Report-Cache'] == expected
        assert response.json()['total_threats'] == total
        return response.json()

    headers = s['headers']['admin']
    original = report(headers, 'MISS', 0)
    assert report(headers, 'HIT', 0) == original
    report(s['headers']['auditor'], 'MISS', 0)
    now[0] += ttl
    report(headers, 'MISS', 0)
    created = s['threats'].post(P + '/threats', headers=headers, json=THREAT)
    assert created.status_code == 201
    path = P + '/threats/' + str(created.json()['id'])
    assert report(headers, 'MISS', 1)['by_severity'] == {'High': 1}
    assert s['threats'].put(path, headers=headers, json={'severity': 'Critical'}).status_code == 200
    assert report(headers, 'MISS', 1)['by_severity'] == {'Critical': 1}
    assert s['threats'].delete(path, headers=headers).status_code == 204
    report(headers, 'MISS', 0)


def test_report_circuit_handles_timeout_throttle_and_recovery(tamer, monkeypatch):
    clock = [0]
    breaker = Circuit(failures=2, cooldown=10, clock=lambda: clock[0])
    monkeypatch.setattr(report_data, 'circuit', lambda *_: breaker)
    calls = []
    original = httpx.Client
    endpoint = P + '/reports/assets'

    def handler(request):
        calls.append(request)
        if len(calls) <= 2:
            raise httpx.ReadTimeout('fixture timeout', request=request)
        return httpx.Response(200, json=[])

    monkeypatch.setattr(httpx, 'Client', lambda **kw: original(transport=httpx.MockTransport(handler), **kw))
    for _ in range(2):
        response = tamer['reports'].get(endpoint, headers=tamer['headers']['admin'])
        assert response.status_code == 503
        assert 'could not be reached' in response.json()['message']
    response = tamer['reports'].get(endpoint, headers=tamer['headers']['admin'])
    assert response.status_code == 503
    assert response.headers['Retry-After'] == '10'
    assert len(calls) == 2

    clock[0] += 10
    probe = breaker.begin()
    with pytest.raises(HTTPException, match='circuit is open'):
        breaker.begin()
    breaker.complete(probe, False)
    clock[0] += 10
    assert tamer['reports'].get(endpoint, headers=tamer['headers']['admin']).status_code == 200
    assert tamer['reports'].get(endpoint, headers=tamer['headers']['admin']).status_code == 200
    assert len(calls) == 4


@pytest.mark.parametrize('app,path', [
    (threats_app, '/threats'), (logs_app, '/logs'), (reports_app, '/reports/threats'),
], ids=['threat', 'log', 'report'])
def test_unexpected_exception_is_sanitized(tamer, monkeypatch, app, path):
    def fail():
        raise RuntimeError('private fixture value')

    monkeypatch.setitem(app.dependency_overrides, get_db, fail)
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get(P + path, headers=tamer['headers']['admin'])
    assert response.status_code == 500
    assert response.json() == {'status': 'error', 'message': 'Internal server error'}

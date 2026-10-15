import httpx
import pytest
from fastapi import HTTPException
from sqlalchemy import select
from shared import clients
from shared.config import settings
from shared.db import SessionLocal
from shared.models import OutboxEvent
from scripts.deliver_events import deliver


def test_http_client_auth_and_outage(monkeypatch):
    original = httpx.Client
    def handler(request):
        assert request.headers['X-Service-Key'] == settings().service_secret
        assert request.headers['Authorization'] == 'Bearer sample-token'
        assert 'token=' not in str(request.url)
        return httpx.Response(200, json={'id':1})
    monkeypatch.setattr(httpx, 'Client', lambda **kw: original(transport=httpx.MockTransport(handler), **kw))
    assert clients.internal_get('http://identity','/identity',token='sample-token') == {'id':1}
    def timeout(request):
        raise httpx.ConnectError('offline',request=request)
    monkeypatch.setattr(httpx, 'Client', lambda **kw: original(transport=httpx.MockTransport(timeout), **kw))
    with pytest.raises(HTTPException) as error:
        clients.internal_get('http://identity','/identity',token='sample-token')
    assert error.value.status_code==503


@pytest.mark.parametrize('status,expected',[(401,401),(404,404),(500,503)])
def test_http_identity_errors(monkeypatch,status,expected):
    original=httpx.Client
    monkeypatch.setattr(httpx,'Client',lambda **kw: original(transport=httpx.MockTransport(lambda request:httpx.Response(status,json={'status':'error'})),**kw))
    with pytest.raises(HTTPException) as error:
        clients.internal_get('http://identity','/identity')
    assert error.value.status_code==expected


def test_delivery_retry_and_idempotency(system,monkeypatch):
    cfg=settings()
    monkeypatch.setattr(cfg,'audit_url','http://external/logs')
    monkeypatch.setattr(cfg,'notification_url','http://external/notifications')
    with SessionLocal() as db:
        db.add(OutboxEvent(target='audit',source_service='users',payload={'action':'test'}))
        db.commit()
    original=httpx.Client
    keys=[]
    def failure(request):
        keys.append(request.headers['Idempotency-Key'])
        return httpx.Response(503)
    monkeypatch.setattr(httpx,'Client',lambda **kw:original(transport=httpx.MockTransport(failure),**kw))
    assert deliver()['failed']==1
    with SessionLocal() as db:
        event=db.scalar(select(OutboxEvent))
        assert event.attempts==1 and event.delivered_at is None
    def success(request):
        keys.append(request.headers['Idempotency-Key'])
        return httpx.Response(201,json={'id':1})
    monkeypatch.setattr(httpx,'Client',lambda **kw:original(transport=httpx.MockTransport(success),**kw))
    assert deliver()['delivered']==1
    assert keys[0]==keys[1]
    assert deliver()['delivered']==0
    with SessionLocal() as db:
        event=db.scalar(select(OutboxEvent))
        assert event.attempts==2 and event.delivered_at is not None


def test_unconfigured_target_cannot_starve_configured_target(system,monkeypatch):
    cfg=settings()
    monkeypatch.setattr(cfg,'audit_url','')
    monkeypatch.setattr(cfg,'notification_url','http://external/notifications')
    with SessionLocal() as db:
        db.add_all([OutboxEvent(target='audit',source_service='users',payload={}) for _ in range(3)])
        db.add(OutboxEvent(target='notification',source_service='incidents',payload={}))
        db.commit()
    original=httpx.Client
    monkeypatch.setattr(httpx,'Client',lambda **kw:original(transport=httpx.MockTransport(lambda request:httpx.Response(201)),**kw))
    assert deliver(limit=1)=={'delivered':1,'failed':0,'unconfigured':3}


@pytest.mark.parametrize('response',[httpx.Response(200,text='not json'),httpx.Response(200,json=['unexpected list'])])
def test_malformed_service_response(monkeypatch,response):
    original=httpx.Client
    monkeypatch.setattr(httpx,'Client',lambda **kw: original(transport=httpx.MockTransport(lambda request:response),**kw))
    with pytest.raises(HTTPException) as error:
        clients.internal_get('http://identity','/identity')
    assert error.value.status_code==503

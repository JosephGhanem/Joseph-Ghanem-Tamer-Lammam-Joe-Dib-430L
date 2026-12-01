import hashlib
import json
from datetime import date as Date, datetime, time, timedelta, timezone

from fastapi import Depends, Header, HTTPException, Path, Query, Request, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from services.audit_logging.models import AuditLog, AuditReceipt, LogSeverity
from services.audit_logging.schemas import DeletedReplay, LogCreate, LogView
from services.tamer_common import PREFIX, application
from shared.auth import current_user, deny, require
from shared.clients import lookup_user
from shared.db import get_db
from shared.events import audit
from shared.models import Role, now
from shared.security import service_auth

app = application('logs', 'Security Audit Logging')
BASE = PREFIX + '/logs'


def writer(request: Request, db=Depends(get_db)):
    if 'X-Service-Key' in request.headers:
        service_auth(request)
        return {'service': True}
    actor = current_user(request, db)
    if actor['role'] != Role.ADMIN:
        deny(db, 'logs', actor['id'], 'Only administrators or authenticated services may create audit records')
    return {'service': False, **actor}


def found(db, log_id):
    record = db.get(AuditLog, log_id)
    if record is None:
        raise HTTPException(404, 'Log not found')
    return record


def replay(db, key, digest, response):
    receipt = db.get(AuditReceipt, key)
    if receipt is None:
        return None
    if receipt.payload_hash != digest:
        raise HTTPException(409, 'Idempotency-Key was already used for a different event')
    response.status_code = 200
    record = db.get(AuditLog, receipt.log_id)
    return record if record is not None else DeletedReplay(log_id=receipt.log_id)


@app.post(BASE, response_model=LogView | DeletedReplay, status_code=201, tags=['Logs'],
          responses={200: {'model': LogView | DeletedReplay, 'description': 'Previously accepted delivery; no new record created'}},
          summary='Record an immutable audit event; service delivery requires a retry key')
def create(body: LogCreate, response: Response, actor=Depends(writer), db=Depends(get_db),
           idempotency_key: str | None = Header(None, min_length=1, max_length=200)):
    if actor['service'] and not idempotency_key:
        raise HTTPException(400, 'Service audit delivery requires Idempotency-Key')
    if not actor['service'] and (body.user_id is None or body.timestamp is not None):
        raise HTTPException(400, 'Administrator-created logs require a user and use the server timestamp')
    if not actor['service'] and not body.description.strip():
        raise HTTPException(400, 'Administrator-created logs require a description')
    digest = hashlib.sha256(json.dumps(body.model_dump(mode='json'), sort_keys=True).encode()).hexdigest()
    if idempotency_key:
        result = replay(db, idempotency_key, digest, response)
        if result is not None:
            return result
    values = body.model_dump(exclude={'timestamp'}, mode='json')
    values['original_user_id'] = body.user_id
    if body.user_id is not None:
        try:
            lookup_user(body.user_id)
        except HTTPException as error:
            if not actor['service'] or error.status_code != 404:
                raise
            # A queued event can arrive after its actor was deleted. Keep the
            # original ID separately, without inventing a user or dropping it.
            values['user_id'] = None
    record = AuditLog(**values, timestamp=body.timestamp or now())
    db.add(record)
    try:
        db.flush()
        if idempotency_key:
            db.add(AuditReceipt(key=idempotency_key, payload_hash=digest, log_id=record.id))
        # Successful ingestion is itself the event; do not recursively log it.
        db.commit()
    except IntegrityError:
        db.rollback()
        if idempotency_key:
            result = replay(db, idempotency_key, digest, response)
            if result is not None:
                return result
        raise HTTPException(409, 'Audit event conflicts with an existing delivery or user reference')
    return record


@app.get(BASE, response_model=list[LogView], tags=['Logs'], summary='List security audit records')
def list_logs(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
              actor=Depends(require(Role.ADMIN, Role.AUDITOR)), db=Depends(get_db)):
    return db.scalars(select(AuditLog).order_by(AuditLog.id).limit(limit).offset(offset)).all()


@app.get(BASE + '/search', response_model=list[LogView], tags=['Logs'], summary='Search logs by user, UTC date, action, severity, and service')
def search(user_id: int | None = Query(None, gt=0), date: Date | None = None,
           action: str | None = Query(None, min_length=1, max_length=100), severity: LogSeverity | None = None,
           related_service: str | None = Query(None, min_length=1, max_length=60),
           limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
           actor=Depends(require(Role.ADMIN, Role.AUDITOR, Role.ANALYST)), db=Depends(get_db)):
    query = select(AuditLog)
    if user_id is not None:
        query = query.where((AuditLog.user_id == user_id) | (AuditLog.original_user_id == user_id))
    if date is not None:
        start = datetime.combine(date, time.min, tzinfo=timezone.utc)
        query = query.where(AuditLog.timestamp >= start)
        if date != Date.max:
            query = query.where(AuditLog.timestamp < start + timedelta(days=1))
    for column, value in [(AuditLog.action, action), (AuditLog.severity, severity.value if severity else None),
                          (AuditLog.related_service, related_service)]:
        if value is not None:
            query = query.where(column == value)
    return db.scalars(query.order_by(AuditLog.id).limit(limit).offset(offset)).all()


@app.get(BASE + '/user/{user_id}', response_model=list[LogView], tags=['Logs'], summary='Retrieve one existing user’s audit records')
def by_user(user_id: int = Path(gt=0), limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
            actor=Depends(require(Role.ADMIN, Role.AUDITOR)), db=Depends(get_db)):
    query = select(AuditLog).where((AuditLog.user_id == user_id) | (AuditLog.original_user_id == user_id))
    rows = db.scalars(query.order_by(AuditLog.id).limit(limit).offset(offset)).all()
    if not rows and (not offset or db.scalar(query.with_only_columns(AuditLog.id).limit(1)) is None):
        lookup_user(user_id)
    return rows


@app.get(BASE + '/{log_id}', response_model=LogView, tags=['Logs'], summary='Retrieve an audit record')
def retrieve(log_id: int = Path(gt=0), actor=Depends(require(Role.ADMIN, Role.AUDITOR, Role.ANALYST)), db=Depends(get_db)):
    return found(db, log_id)


@app.delete(BASE + '/{log_id}', status_code=204, tags=['Logs'], summary='Administrator deletion; original receipt is retained')
def delete(log_id: int = Path(gt=0), actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    db.delete(found(db, log_id))
    audit(db, 'logs', 'audit_record_deleted', actor['id'], f'Administrator deleted audit record {log_id}', 'Warning')
    db.commit()
    return Response(status_code=204)

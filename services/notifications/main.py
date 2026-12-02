import hashlib
import json
from fastapi import Depends, Header, HTTPException, Path, Query, Request, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from services.joe_common import PREFIX, application, found
from services.joe_readiness import add_readiness
from services.notifications.overdue import issue_reminders
from services.notifications.models import Notification, NotificationReceipt, NotificationStatus, NotificationType
from services.notifications.schemas import DeletedReplay, NotificationCreate, NotificationView
from shared.auth import current_user, deny, require
from shared.clients import lookup_user
from shared.db import get_db
from shared.events import audit
from shared.models import Criticality, Role, now
from shared.security import service_auth

app = application('notifications', 'Notification and Alert Management')
add_readiness(app, 'users')
BASE = PREFIX + '/notifications'


def writer(request: Request, db=Depends(get_db)):
    if 'X-Service-Key' in request.headers:
        service_auth(request)
        return {'service': True, 'id': None}
    actor = current_user(request, db)
    if actor['role'] != Role.ADMIN:
        deny(db, 'notifications', actor['id'], 'Only administrators or authenticated services may create notifications')
    return {**actor, 'service': False}


def scope(db, actor, user_id):
    if actor['role'] not in (Role.ADMIN, Role.AUDITOR) and actor['id'] != user_id:
        deny(db, 'notifications', actor['id'], 'Notification belongs to another user')


def replay(db, key, digest, response):
    receipt = db.get(NotificationReceipt, key)
    if receipt is None:
        return None
    if receipt.payload_hash != digest:
        raise HTTPException(409, 'Idempotency-Key was already used for a different event')
    response.status_code = 200
    return db.get(Notification, receipt.notification_id) or DeletedReplay(notification_id=receipt.notification_id)


@app.post(BASE, response_model=NotificationView | DeletedReplay, status_code=201, tags=['Notifications'],
          responses={200: {'description': 'Previously accepted event; no duplicate created'}}, summary='Create a user notification; service retries require an idempotency key')
def create(body: NotificationCreate, response: Response, actor=Depends(writer), db=Depends(get_db),
           idempotency_key: str | None = Header(None, min_length=1, max_length=200)):
    if actor['service'] and not idempotency_key:
        raise HTTPException(400, 'Service notification delivery requires Idempotency-Key')
    digest = hashlib.sha256(json.dumps(body.model_dump(mode='json'), sort_keys=True).encode()).hexdigest()
    if idempotency_key:
        result = replay(db, idempotency_key, digest, response)
        if result is not None:
            return result
    lookup_user(body.user_id)
    record = Notification(**body.model_dump(mode='json'))
    db.add(record)
    try:
        db.flush()
        if idempotency_key:
            db.add(NotificationReceipt(key=idempotency_key, payload_hash=digest, notification_id=record.id))
        audit(db, 'notifications', 'notification_created', actor['id'], f'Notification {record.id}')
        db.commit()
    except IntegrityError:
        db.rollback()
        if idempotency_key:
            result = replay(db, idempotency_key, digest, response)
            if result is not None:
                return result
        raise HTTPException(409, 'Notification conflicts with an existing delivery or recipient')
    return record


@app.get(BASE + '/search', response_model=list[NotificationView], tags=['Notifications'], summary='Search alerts; analysts are restricted to their own')
def search(user_id: int | None = Query(None, gt=0), notification_type: NotificationType | None = None,
           severity: Criticality | None = None, status: NotificationStatus | None = None,
           limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
           actor=Depends(require(Role.ADMIN, Role.ANALYST, Role.AUDITOR)), db=Depends(get_db)):
    if actor['role'] == Role.ANALYST:
        if user_id is not None:
            scope(db, actor, user_id)
        user_id = actor['id']
    query = select(Notification)
    for column, value in [(Notification.user_id, user_id), (Notification.notification_type, notification_type),
                          (Notification.severity, severity), (Notification.status, status)]:
        if value is not None:
            query = query.where(column == value)
    return db.scalars(query.order_by(Notification.id).limit(limit).offset(offset)).all()


@app.get(BASE + '/user/{user_id}', response_model=list[NotificationView], tags=['Notifications'], summary='List a user’s notifications with ownership checks')
def by_user(user_id: int = Path(gt=0), limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
            actor=Depends(require(*Role)), db=Depends(get_db)):
    scope(db, actor, user_id)
    lookup_user(user_id)
    return db.scalars(select(Notification).where(Notification.user_id == user_id).order_by(Notification.id).limit(limit).offset(offset)).all()


@app.post(BASE + '/workflow-alerts/scan', tags=['Notifications'],
          summary='Create reminders for overdue critical alerts')
def scan_workflows(actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    return issue_reminders(db)


@app.get(BASE + '/{notification_id}', response_model=NotificationView, tags=['Notifications'], summary='Retrieve a notification visible to the caller')
def retrieve(notification_id: int = Path(gt=0), actor=Depends(require(*Role)), db=Depends(get_db)):
    record = found(db, Notification, notification_id)
    scope(db, actor, record.user_id)
    return record


@app.put(BASE + '/{notification_id}/read', response_model=NotificationView, tags=['Notifications'], summary='Mark a notification read; repeat calls preserve the first read time')
def read(notification_id: int = Path(gt=0), actor=Depends(require(Role.ADMIN, Role.ANALYST, Role.EMPLOYEE)), db=Depends(get_db)):
    record = found(db, Notification, notification_id, lock=True)
    scope(db, actor, record.user_id)
    if record.status != 'Read':
        record.status, record.read_at = 'Read', now()
        audit(db, 'notifications', 'notification_read', actor['id'], f'Notification {record.id}')
        db.commit()
    return record


@app.delete(BASE + '/{notification_id}', status_code=204, tags=['Notifications'], summary='Administrator deletion; delivery receipt is retained')
def delete(notification_id: int = Path(gt=0), actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    db.delete(found(db, Notification, notification_id))
    audit(db, 'notifications', 'notification_deleted', actor['id'], f'Notification {notification_id}')
    db.commit()
    return Response(status_code=204)

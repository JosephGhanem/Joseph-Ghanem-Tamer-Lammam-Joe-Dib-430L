"""Joe's services share the team's identity API, errors, and audit outbox."""
from fastapi import HTTPException
from shared.app import application as shared_application
from shared.clients import lookup_user
from shared.models import Role

PREFIX = '/Joe-Dib'


def application(service, title):
    return shared_application(service, 'Joe Dib — ' + title, prefix=PREFIX, sprint2=True, validation_status=400)


def active_analyst(user_id):
    user = lookup_user(user_id)
    if user['role'] != Role.ANALYST or user['account_status'] != 'Active':
        raise HTTPException(400, 'Assigned user must be an active Security Analyst')


def found(db, model, record_id, lock=False):
    from sqlalchemy import select
    query = select(model).where(model.id == record_id)
    record = db.scalar(query.with_for_update() if lock else query)
    if record is None:
        raise HTTPException(404, model.__name__ + ' not found')
    return record

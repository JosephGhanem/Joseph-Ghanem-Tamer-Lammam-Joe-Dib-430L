from fastapi import Depends, HTTPException, Query
from sqlalchemy import select

from shared.app import application
from shared.auth import deny, require
from shared.clients import lookup_asset, lookup_user
from shared.config import PREFIX
from shared.db import get_db
from shared.events import audit, notification
from shared.models import Incident, IncidentStatus, InvestigationNote, Role, now
from shared.schemas import Assignment, IncidentCreate, IncidentDetail, IncidentView, NoteCreate, NoteView, StatusUpdate
from shared.security import service_auth

app = application('incidents', 'Joseph Ghanem — Incident Management', sprint2=True)
BASE = PREFIX+'/incidents'


def found(db, incident_id, lock=False):
    query = select(Incident).where(Incident.id == incident_id)
    if lock:
        query = query.with_for_update()
    incident = db.scalar(query)
    if incident is None:
        raise HTTPException(404, 'Incident not found')
    return incident


def check_scope(db, actor, incident):
    if actor['role'] in (Role.ADMIN, Role.AUDITOR):
        return
    if actor['role'] == Role.ANALYST and incident.assigned_analyst_id == actor['id']:
        return
    if actor['role'] == Role.EMPLOYEE and incident.reporter_id == actor['id']:
        return
    deny(db, 'incidents', actor['id'], 'Incident is outside your assignment or ownership')


@app.get(PREFIX+'/internal/related-assets', dependencies=[Depends(service_auth)], include_in_schema=False)
def related_assets(analyst_id: int, db=Depends(get_db)):
    return {'asset_ids': list(db.scalars(select(Incident.asset_id).where(Incident.assigned_analyst_id == analyst_id).distinct()).all())}


@app.get(PREFIX+'/internal/assets/{asset_id}/access', dependencies=[Depends(service_auth)], include_in_schema=False)
def asset_access(asset_id: int, analyst_id: int, db=Depends(get_db)):
    match = db.scalar(select(Incident.id).where(Incident.asset_id == asset_id, Incident.assigned_analyst_id == analyst_id).limit(1))
    return {'allowed': match is not None}


@app.post(BASE, response_model=IncidentView, status_code=201, tags=['Incidents'], summary='Report an incident')
def create(body: IncidentCreate, actor=Depends(require(Role.ADMIN, Role.EMPLOYEE)), db=Depends(get_db)):
    if actor['role'] != Role.ADMIN and body.reporter_id != actor['id']:
        deny(db, 'incidents', actor['id'], 'Reporter must be your own account')
    lookup_user(body.reporter_id)
    lookup_asset(body.asset_id)
    incident = Incident(**body.model_dump(mode='json'))
    db.add(incident)
    db.flush()
    audit(db, 'incidents', 'incident_created', actor['id'], f'Incident {incident.id}')
    db.commit()
    return incident


@app.get(BASE, response_model=list[IncidentView], tags=['Incidents'], summary='List incidents visible to the current user')
def list_incidents(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0), actor=Depends(require(*Role)), db=Depends(get_db)):
    query = select(Incident)
    if actor['role'] == Role.ANALYST:
        query = query.where(Incident.assigned_analyst_id == actor['id'])
    elif actor['role'] == Role.EMPLOYEE:
        query = query.where(Incident.reporter_id == actor['id'])
    return db.scalars(query.order_by(Incident.id).limit(limit).offset(offset)).all()


@app.get(BASE+'/{incident_id}', response_model=IncidentDetail, tags=['Incidents'], summary='Retrieve an incident and investigation notes')
def retrieve(incident_id: int, actor=Depends(require(*Role)), db=Depends(get_db)):
    incident = found(db, incident_id)
    check_scope(db, actor, incident)
    payload = IncidentView.model_validate(incident).model_dump()
    notes = db.scalars(select(InvestigationNote).where(InvestigationNote.incident_id == incident_id).order_by(InvestigationNote.id)).all()
    return {**payload, 'notes': notes}


@app.put(BASE+'/{incident_id}/assign', response_model=IncidentView, tags=['Incidents'], summary='Assign an active security analyst')
def assign(incident_id: int, body: Assignment, actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    incident = found(db, incident_id, lock=True)
    if incident.status == IncidentStatus.CLOSED:
        raise HTTPException(409, 'Closed incidents cannot be reassigned')
    analyst = lookup_user(body.analyst_id)
    if analyst['role'] != Role.ANALYST or analyst['account_status'] != 'Active':
        raise HTTPException(422, 'Assignee must be an active Security Analyst')
    if incident.assigned_analyst_id == body.analyst_id:
        return incident
    incident.assigned_analyst_id = body.analyst_id
    audit(db, 'incidents', 'incident_assigned', actor['id'], f'Incident {incident_id} assigned to analyst {body.analyst_id}')
    notification(db, body.analyst_id, incident_id)
    db.commit()
    return incident


@app.put(BASE+'/{incident_id}/status', response_model=IncidentView, tags=['Incidents'], summary='Advance one lifecycle step')
def status(incident_id: int, body: StatusUpdate, actor=Depends(require(Role.ADMIN, Role.ANALYST)), db=Depends(get_db)):
    incident = found(db, incident_id, lock=True)
    check_scope(db, actor, incident)
    steps = list(IncidentStatus)
    index = steps.index(IncidentStatus(incident.status))
    if index == len(steps)-1 or body.status != steps[index+1]:
        raise HTTPException(409, 'Allowed lifecycle: Open → Under Investigation → Mitigated → Resolved → Closed')
    if body.status == IncidentStatus.INVESTIGATING and incident.assigned_analyst_id is None:
        raise HTTPException(409, 'Assign an analyst before starting investigation')
    incident.status = body.status.value
    if body.status == IncidentStatus.RESOLVED:
        incident.resolved_at = now()
    audit(db, 'incidents', 'incident_status_updated', actor['id'], f'Incident {incident_id}: {body.status.value}')
    db.commit()
    return incident


@app.post(BASE+'/{incident_id}/notes', response_model=NoteView, status_code=201, tags=['Incidents'], summary='Add an investigation note')
def note(incident_id: int, body: NoteCreate, actor=Depends(require(Role.ADMIN, Role.ANALYST)), db=Depends(get_db)):
    incident = found(db, incident_id, lock=True)
    check_scope(db, actor, incident)
    if incident.status == IncidentStatus.CLOSED:
        raise HTTPException(409, 'Closed incidents cannot receive new notes')
    note = InvestigationNote(incident_id=incident_id, analyst_id=actor['id'], content=body.content)
    db.add(note)
    audit(db, 'incidents', 'investigation_note_added', actor['id'], f'Incident {incident_id}')
    db.commit()
    return note

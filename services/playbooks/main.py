from fastapi import Depends, HTTPException, Path, Query, Response
from sqlalchemy import func, select
from services.joe_common import PREFIX, active_analyst, application, found
from services.playbooks.models import ActionHistory, ActionStatus, Playbook, ResponseAction
from services.playbooks.schemas import ActionCreate, ActionDetail, ActionUpdate, ActionView, PlaybookCreate, PlaybookDetail, PlaybookView
from shared.auth import deny, require
from shared.db import get_db
from shared.events import audit
from shared.models import Criticality, Role, now

app = application('playbooks', 'Security Playbooks and Response Actions')
BASE = PREFIX + '/playbooks'
READ = (Role.ADMIN, Role.ANALYST, Role.AUDITOR)


def history(db, record, actor, previous=None):
    db.add(ActionHistory(action_id=record.id, playbook_id=record.playbook_id, actor_id=actor['id'],
                         previous_status=previous, status=record.status, assigned_user_id=record.assigned_user_id,
                         description=record.description, step_number=record.step_number))


@app.post(BASE, response_model=PlaybookView, status_code=201, tags=['Playbooks'], summary='Create an incident response playbook')
def create(body: PlaybookCreate, actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    record = Playbook(**body.model_dump(mode='json'), created_by=actor['id'])
    db.add(record)
    db.flush()
    audit(db, 'playbooks', 'playbook_created', actor['id'], f'Playbook {record.id}')
    db.commit()
    return record


@app.get(BASE, response_model=list[PlaybookView], tags=['Playbooks'], summary='List response playbooks')
def listing(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
            actor=Depends(require(*READ)), db=Depends(get_db)):
    return db.scalars(select(Playbook).order_by(Playbook.id).limit(limit).offset(offset)).all()


@app.get(BASE + '/recommendations', response_model=list[PlaybookView], tags=['Playbooks'],
         summary='Recommend playbooks matching incident category and severity')
def recommendations(category: str = Query(min_length=1, max_length=100),
                    severity: Criticality = Query(), limit: int = Query(10, ge=1, le=50),
                    actor=Depends(require(*READ)), db=Depends(get_db)):
    category = category.strip()
    if not category:
        raise HTTPException(400, 'Incident category cannot be blank')
    query = (select(Playbook)
             .where(func.lower(func.btrim(Playbook.incident_category)) == func.lower(category),
                    Playbook.severity == severity.value)
             .order_by(Playbook.id).limit(limit))
    return db.scalars(query).all()


@app.get(BASE + '/{playbook_id}', response_model=PlaybookDetail, tags=['Playbooks'], summary='Retrieve ordered actions, execution history, and completion totals')
def retrieve(playbook_id: int = Path(gt=0), actor=Depends(require(*READ)), db=Depends(get_db)):
    record = found(db, Playbook, playbook_id)
    actions = db.scalars(select(ResponseAction).where(ResponseAction.playbook_id == playbook_id).order_by(ResponseAction.step_number)).all()
    records = db.scalars(select(ActionHistory).where(ActionHistory.playbook_id == playbook_id).order_by(ActionHistory.id)).all()
    grouped = {}
    for entry in records:
        grouped.setdefault(entry.action_id, []).append(entry)
    details = [{**ActionView.model_validate(action).model_dump(), 'history': grouped.get(action.id, [])} for action in actions]
    complete = sum(action.status == 'Completed' for action in actions)
    return {**PlaybookView.model_validate(record).model_dump(), 'actions': details,
            'total_actions': len(actions), 'completed_actions': complete,
            'completion_percent': round(complete * 100 / len(actions), 2) if actions else 0.0}


@app.post(BASE + '/{playbook_id}/actions', response_model=ActionView, status_code=201, tags=['Playbooks'], summary='Append the next ordered action to a playbook')
def add_action(body: ActionCreate, playbook_id: int = Path(gt=0),
               actor=Depends(require(Role.ADMIN, Role.ANALYST)), db=Depends(get_db)):
    found(db, Playbook, playbook_id, lock=True)
    highest = db.scalar(select(func.max(ResponseAction.step_number)).where(ResponseAction.playbook_id == playbook_id)) or 0
    if body.step_number != highest + 1:
        raise HTTPException(409, 'Step number must be the next consecutive number')
    assignee = body.assigned_user_id
    if actor['role'] == Role.ANALYST:
        if assignee is not None and assignee != actor['id']:
            deny(db, 'playbooks', actor['id'], 'Analysts may only assign actions to themselves')
        assignee = actor['id']
    if assignee is not None:
        active_analyst(assignee)
    action = ResponseAction(playbook_id=playbook_id, description=body.description, step_number=body.step_number,
                            assigned_user_id=assignee, status='Pending')
    db.add(action)
    db.flush()
    history(db, action, actor)
    audit(db, 'playbooks', 'response_action_added', actor['id'], f'Action {action.id} in playbook {playbook_id}')
    db.commit()
    return action


@app.put(PREFIX + '/actions/{action_id}/status', response_model=ActionView, tags=['Playbooks'], summary='Assign an action or advance Pending → In Progress → Completed')
def update_action(body: ActionUpdate, action_id: int = Path(gt=0),
                  actor=Depends(require(Role.ADMIN, Role.ANALYST)), db=Depends(get_db)):
    # Serialize all mutations of one playbook, including append and deletion.
    initial = found(db, ResponseAction, action_id)
    found(db, Playbook, initial.playbook_id, lock=True)
    db.refresh(initial)
    action = initial
    if actor['role'] == Role.ANALYST:
        if action.assigned_user_id not in (None, actor['id']):
            deny(db, 'playbooks', actor['id'], 'Action is assigned to another analyst')
        if body.assigned_user_id not in (None, actor['id']):
            deny(db, 'playbooks', actor['id'], 'Analysts may only claim actions for themselves')
    if action.status == 'Completed':
        raise HTTPException(409, 'Completed actions cannot be changed')
    if body.assigned_user_id is not None:
        active_analyst(body.assigned_user_id)
        action.assigned_user_id = body.assigned_user_id
    if actor['role'] == Role.ANALYST and action.assigned_user_id is None:
        action.assigned_user_id = actor['id']
    previous = action.status
    if body.status is not None:
        expected = {'Pending': 'In Progress', 'In Progress': 'Completed'}[action.status]
        if body.status != expected:
            raise HTTPException(409, 'Allowed action lifecycle: Pending → In Progress → Completed')
        earlier = db.scalar(select(ResponseAction.id).where(ResponseAction.playbook_id == action.playbook_id,
                            ResponseAction.step_number < action.step_number, ResponseAction.status != 'Completed').limit(1))
        if earlier is not None:
            raise HTTPException(409, 'Complete earlier actions before starting this step')
        if action.assigned_user_id is None:
            raise HTTPException(409, 'Assign an active analyst before starting an action')
        active_analyst(action.assigned_user_id)
    if body.completed_at is not None and body.status != ActionStatus.COMPLETED:
        raise HTTPException(400, 'Completion date can only be set when entering Completed')
    if body.status == ActionStatus.COMPLETED:
        timestamp = body.completed_at or now()
        started = db.scalar(select(func.max(ActionHistory.changed_at)).where(ActionHistory.action_id == action.id,
                            ActionHistory.status == 'In Progress'))
        if timestamp > now() or (started is not None and timestamp < started):
            raise HTTPException(400, 'Completion date must be between action start and now')
        action.completed_at = timestamp
    if body.status is not None:
        action.status = body.status.value
    history(db, action, actor, previous)
    audit(db, 'playbooks', 'response_action_updated', actor['id'], f'Action {action.id}: {action.status}')
    db.commit()
    return action


@app.delete(BASE + '/{playbook_id}', status_code=204, tags=['Playbooks'], summary='Delete a playbook and actions while retaining execution history')
def delete(playbook_id: int = Path(gt=0), actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    db.delete(found(db, Playbook, playbook_id, lock=True))
    audit(db, 'playbooks', 'playbook_deleted', actor['id'], f'Playbook {playbook_id}')
    db.commit()
    return Response(status_code=204)

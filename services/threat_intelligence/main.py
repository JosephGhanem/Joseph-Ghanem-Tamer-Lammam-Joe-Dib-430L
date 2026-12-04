from datetime import date

from fastapi import Depends, HTTPException, Path, Query, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from services.tamer_common import PREFIX, application
from services.threat_intelligence.analytics import SeverityTrend, severity_trend
from services.threat_intelligence.models import Threat, ThreatType
from services.threat_intelligence.schemas import ThreatCreate, ThreatUpdate, ThreatView, canonical_value
from shared.auth import require
from shared.db import get_db
from shared.events import audit, alert
from shared.models import Criticality, Role

app = application('threats', 'Threat Intelligence')
BASE = PREFIX + '/threats'


def found(db, threat_id):
    threat = db.get(Threat, threat_id)
    if threat is None:
        raise HTTPException(404, 'Threat not found')
    return threat


@app.post(BASE, response_model=ThreatView, status_code=201, tags=['Threats'], summary='Create a unique threat indicator')
def create(body: ThreatCreate, actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    threat = Threat(**body.model_dump(mode='json'))
    db.add(threat)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, 'A threat with this type and normalized value already exists')
    audit(db, 'threats', 'threat_created', actor['id'], f'Threat {threat.id}')
    alert(db, 'threats', actor['id'], 'Threat Alert', threat.severity,
          'Threat indicator registered', f'Threat {threat.id} was added to threat intelligence.')
    db.commit()
    return threat


@app.get(BASE, response_model=list[ThreatView], tags=['Threats'], summary='List threat indicators')
def list_threats(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
                actor=Depends(require(Role.ADMIN, Role.ANALYST, Role.AUDITOR)), db=Depends(get_db)):
    return db.scalars(select(Threat).order_by(Threat.id).limit(limit).offset(offset)).all()


@app.get(BASE + '/search', response_model=list[ThreatView], tags=['Threats'], summary='Search threats using combined filters')
def search(threat_type: ThreatType | None = None, threat_value: str | None = Query(None, min_length=1, max_length=512),
           severity: Criticality | None = None, source: str | None = Query(None, min_length=1, max_length=255),
           limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
           actor=Depends(require(Role.ADMIN, Role.ANALYST)), db=Depends(get_db)):
    query = select(Threat)
    if threat_type:
        query = query.where(Threat.threat_type == threat_type.value)
    if threat_value is not None:
        try:
            value = canonical_value(threat_type, threat_value) if threat_type else threat_value.strip()
        except ValueError as error:
            raise HTTPException(400, str(error))
        query = query.where(Threat.threat_value == value)
    if severity:
        query = query.where(Threat.severity == severity.value)
    if source:
        query = query.where(Threat.source.contains(source, autoescape=True))
    return db.scalars(query.order_by(Threat.id).limit(limit).offset(offset)).all()


@app.get(BASE + '/analytics/severity-trend', response_model=SeverityTrend, tags=['Analytics'])
def trend(start: date, end: date, actor=Depends(require(Role.ADMIN, Role.ANALYST, Role.AUDITOR)), db=Depends(get_db)):
    return severity_trend(db, start, end)


@app.get(BASE + '/{threat_id}', response_model=ThreatView, tags=['Threats'], summary='Retrieve a threat indicator')
def retrieve(threat_id: int = Path(gt=0), actor=Depends(require(Role.ADMIN, Role.ANALYST, Role.AUDITOR)), db=Depends(get_db)):
    return found(db, threat_id)


@app.put(BASE + '/{threat_id}', response_model=ThreatView, tags=['Threats'], summary='Update threat description, severity, or source')
def update(body: ThreatUpdate, threat_id: int = Path(gt=0), actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    threat = found(db, threat_id)
    for key, value in body.model_dump(exclude_unset=True, mode='json').items():
        setattr(threat, key, value)
    audit(db, 'threats', 'threat_updated', actor['id'], f'Threat {threat_id}')
    db.commit()
    return threat


@app.delete(BASE + '/{threat_id}', status_code=204, tags=['Threats'], summary='Delete a threat indicator')
def delete(threat_id: int = Path(gt=0), actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    db.delete(found(db, threat_id))
    audit(db, 'threats', 'threat_deleted', actor['id'], f'Threat {threat_id}')
    db.commit()
    return Response(status_code=204)

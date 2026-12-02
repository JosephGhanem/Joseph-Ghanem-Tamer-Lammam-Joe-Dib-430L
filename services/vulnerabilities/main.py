from fastapi import Depends, HTTPException, Path, Query, Response
from sqlalchemy import select
from services.joe_common import PREFIX, application, found
from services.joe_readiness import add_readiness
from services.vulnerabilities.models import Vulnerability, VulnerabilityStatus
from services.vulnerabilities.schemas import VulnerabilityCreate, VulnerabilityUpdate, VulnerabilityView
from shared.auth import require
from shared.clients import lookup_asset
from shared.db import get_db
from shared.events import audit, alert
from shared.models import Criticality, Role, now

app = application('vulnerabilities', 'Vulnerability Management')
add_readiness(app, 'users', 'assets')
BASE = PREFIX + '/vulnerabilities'
READ = (Role.ADMIN, Role.ANALYST, Role.AUDITOR)


@app.post(BASE, response_model=VulnerabilityView, status_code=201, tags=['Vulnerabilities'], summary='Register an asset vulnerability')
def create(body: VulnerabilityCreate, actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    lookup_asset(body.asset_id)
    record = Vulnerability(**body.model_dump(mode='json'))
    db.add(record)
    db.flush()
    audit(db, 'vulnerabilities', 'vulnerability_created', actor['id'], f'Vulnerability {record.id}')
    alert(db, 'vulnerabilities', actor['id'], 'Vulnerability Alert', record.severity,
          'Asset vulnerability discovered', f'Vulnerability {record.id} affects asset {record.asset_id}.')
    db.commit()
    return record


@app.get(BASE, response_model=list[VulnerabilityView], tags=['Vulnerabilities'], summary='List vulnerabilities with pagination')
def listing(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
            actor=Depends(require(*READ)), db=Depends(get_db)):
    return db.scalars(select(Vulnerability).order_by(Vulnerability.id).limit(limit).offset(offset)).all()


@app.get(BASE + '/search', response_model=list[VulnerabilityView], tags=['Vulnerabilities'], summary='Search by CVE, severity, asset, and remediation status')
def search(cve_identifier: str | None = Query(None, min_length=1, max_length=40), severity: Criticality | None = None,
           asset_id: int | None = Query(None, gt=0), status: VulnerabilityStatus | None = None,
           limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
           actor=Depends(require(*READ)), db=Depends(get_db)):
    query = select(Vulnerability)
    for column, value in [(Vulnerability.cve_identifier, cve_identifier.strip().upper() if cve_identifier else None),
                          (Vulnerability.severity, severity), (Vulnerability.asset_id, asset_id), (Vulnerability.status, status)]:
        if value is not None:
            query = query.where(column == value)
    return db.scalars(query.order_by(Vulnerability.id).limit(limit).offset(offset)).all()


@app.get(BASE + '/{vulnerability_id}', response_model=VulnerabilityView, tags=['Vulnerabilities'], summary='Retrieve a vulnerability')
def retrieve(vulnerability_id: int = Path(gt=0), actor=Depends(require(*READ)), db=Depends(get_db)):
    return found(db, Vulnerability, vulnerability_id)


@app.put(BASE + '/{vulnerability_id}', response_model=VulnerabilityView, tags=['Vulnerabilities'], summary='Update details or advance one remediation step')
def update(body: VulnerabilityUpdate, vulnerability_id: int = Path(gt=0),
           actor=Depends(require(Role.ADMIN, Role.ANALYST)), db=Depends(get_db)):
    record = found(db, Vulnerability, vulnerability_id, lock=True)
    values = body.model_dump(exclude_unset=True, mode='json', exclude={'resolved_at'})
    if body.status is not None:
        steps = list(VulnerabilityStatus)
        index = steps.index(VulnerabilityStatus(record.status))
        if index == len(steps) - 1 or body.status != steps[index + 1]:
            raise HTTPException(409, 'Allowed lifecycle: Open → Under Investigation → In Progress → Resolved → Closed')
    if body.resolved_at is not None and body.status != VulnerabilityStatus.RESOLVED:
        raise HTTPException(400, 'Resolution date can only be set when entering Resolved')
    if body.status == VulnerabilityStatus.RESOLVED:
        timestamp = body.resolved_at or now()
        if timestamp < record.created_at or timestamp > now():
            raise HTTPException(400, 'Resolution date must be between creation time and now')
        record.resolved_at = timestamp
    for key, value in values.items():
        setattr(record, key, value)
    audit(db, 'vulnerabilities', 'vulnerability_updated', actor['id'], f'Vulnerability {record.id}')
    db.commit()
    return record


@app.delete(BASE + '/{vulnerability_id}', status_code=204, tags=['Vulnerabilities'], summary='Administrator deletion of a vulnerability')
def delete(vulnerability_id: int = Path(gt=0), actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    db.delete(found(db, Vulnerability, vulnerability_id))
    audit(db, 'vulnerabilities', 'vulnerability_deleted', actor['id'], f'Vulnerability {vulnerability_id}')
    db.commit()
    return Response(status_code=204)

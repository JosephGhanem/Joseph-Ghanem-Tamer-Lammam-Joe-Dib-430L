from ipaddress import ip_address as parse_ip
from fastapi import Depends, HTTPException, Query, Response
from sqlalchemy import select

from shared.app import application
from shared.auth import current_user, deny, require
from shared.clients import lookup_user, related_asset
from shared.config import PREFIX
from shared.db import get_db
from shared.events import audit
from shared.models import Asset, AssetHistory, AssetType, Criticality, Role
from shared.schemas import AssetCreate, AssetUpdate, AssetView, HistoryView
from shared.security import service_auth

app = application('assets', 'Joseph Ghanem — Asset Management', sprint2=True)
BASE = PREFIX+'/assets'


def found(db, asset_id):
    asset = db.get(Asset, asset_id)
    if asset is None:
        raise HTTPException(404, 'Asset not found')
    return asset


def check_view(db, actor, asset_id):
    if actor['role'] in (Role.ADMIN, Role.AUDITOR):
        return
    if actor['role'] == Role.ANALYST and related_asset(asset_id, actor['id']):
        return
    deny(db, 'assets', actor['id'], 'Asset access requires an assigned related incident')


def history(db, asset, actor_id, action):
    db.add(AssetHistory(asset_id=asset.id, actor_id=actor_id, action=action, snapshot=AssetView.model_validate(asset).model_dump(mode='json')))


@app.get(PREFIX+'/internal/assets/{asset_id}', dependencies=[Depends(service_auth)], include_in_schema=False)
def internal_asset(asset_id: int, db=Depends(get_db)):
    asset = found(db, asset_id)
    return {'id': asset.id}


@app.post(BASE, response_model=AssetView, status_code=201, tags=['Assets'], summary='Create an asset')
def create(body: AssetCreate, actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    lookup_user(body.owner_id)
    asset = Asset(**body.model_dump(mode='json'))
    db.add(asset)
    db.flush()
    history(db, asset, actor['id'], 'created')
    audit(db, 'assets', 'asset_created', actor['id'], f'Asset {asset.id}')
    db.commit()
    return asset


@app.get(BASE, response_model=list[AssetView], tags=['Assets'], summary='List assets')
def list_assets(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0), actor=Depends(require(Role.ADMIN, Role.AUDITOR)), db=Depends(get_db)):
    return db.scalars(select(Asset).order_by(Asset.id).limit(limit).offset(offset)).all()


@app.get(BASE+'/search', response_model=list[AssetView], tags=['Assets'], summary='Search assets by combined filters')
def search(name: str | None = Query(None, min_length=1, max_length=150), asset_type: AssetType | None = None, ip_address: str | None = None, department: str | None = Query(None, min_length=1, max_length=100), criticality: Criticality | None = None, limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0), actor=Depends(require(Role.ADMIN, Role.AUDITOR, Role.ANALYST)), db=Depends(get_db)):
    query = select(Asset)
    if name:
        query = query.where(Asset.name.contains(name, autoescape=True))
    if asset_type:
        query = query.where(Asset.asset_type == asset_type.value)
    if ip_address is not None:
        try:
            value = str(parse_ip(ip_address))
        except ValueError:
            raise HTTPException(422, 'Invalid IP address')
        query = query.where(Asset.ip_address == value)
    if department:
        query = query.where(Asset.department == department)
    if criticality:
        query = query.where(Asset.criticality == criticality.value)
    # Analysts must be filtered before pagination; IDs are obtained through the incident API.
    if actor['role'] == Role.ANALYST:
        from shared.clients import internal_get
        from shared.config import settings
        ids = internal_get(settings().incidents_url, '/related-assets', {'analyst_id': actor['id']})['asset_ids']
        query = query.where(Asset.id.in_(ids))
    return db.scalars(query.order_by(Asset.id).limit(limit).offset(offset)).all()


@app.get(BASE+'/{asset_id}', response_model=AssetView, tags=['Assets'], summary='Retrieve an asset')
def retrieve(asset_id: int, actor=Depends(require(Role.ADMIN, Role.AUDITOR, Role.ANALYST)), db=Depends(get_db)):
    check_view(db, actor, asset_id)
    return found(db, asset_id)


@app.get(BASE+'/{asset_id}/history', response_model=list[HistoryView], tags=['Assets'], summary='Retrieve asset change history')
def asset_history(asset_id: int, limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0), actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    return db.scalars(select(AssetHistory).where(AssetHistory.asset_id == asset_id).order_by(AssetHistory.id).limit(limit).offset(offset)).all()


@app.put(BASE+'/{asset_id}', response_model=AssetView, tags=['Assets'], summary='Update an asset')
def update(asset_id: int, body: AssetUpdate, actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    asset = found(db, asset_id)
    if body.owner_id is not None:
        lookup_user(body.owner_id)
    for key, value in body.model_dump(exclude_unset=True, mode='json').items():
        setattr(asset, key, value)
    history(db, asset, actor['id'], 'updated')
    audit(db, 'assets', 'asset_updated', actor['id'], f'Asset {asset_id}')
    db.commit()
    return asset


@app.delete(BASE+'/{asset_id}', status_code=204, tags=['Assets'], summary='Delete an unreferenced asset')
def delete(asset_id: int, actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    asset = found(db, asset_id)
    history(db, asset, actor['id'], 'deleted')
    db.delete(asset)
    audit(db, 'assets', 'asset_deleted', actor['id'], f'Asset {asset_id}')
    db.commit()
    return Response(status_code=204)

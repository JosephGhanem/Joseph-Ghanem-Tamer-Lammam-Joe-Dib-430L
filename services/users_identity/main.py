from fastapi import Depends, HTTPException, Query, Request, Response
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from services.users_identity.rate_limit import limit_authentication
from shared.app import application
from shared.auth import current_user, deny, local_identity, require
from shared.config import PREFIX, settings
from shared.db import get_db
from shared.events import audit
from shared.models import AccountStatus, Role, User, now
from shared.schemas import Login, ProfileUpdate, Register, RoleUpdate, StateUpdate, UserView, TokenView, PermissionView
from shared.security import DUMMY_HASH, bearer, make_token, passwords, service_auth

app = application('users', 'Joseph Ghanem — Users and Identity', sprint2=True)
BASE = PREFIX+'/users'


def found(db, user_id):
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(404, 'User not found')
    return user


@app.get(PREFIX+'/internal/identity', dependencies=[Depends(service_auth)], include_in_schema=False)
def identity(request: Request, db=Depends(get_db)):
    return local_identity(bearer(request), db)


@app.get(PREFIX+'/internal/users/{user_id}', dependencies=[Depends(service_auth)], include_in_schema=False)
def internal_user(user_id: int, db=Depends(get_db)):
    user = found(db, user_id)
    return {'id': user.id, 'role': user.role, 'account_status': user.account_status}


@app.post(BASE+'/register', response_model=UserView, status_code=201, dependencies=[Depends(limit_authentication)], tags=['Users'], summary='Register a user')
def register(body: Register, request: Request, db=Depends(get_db)):
    token = bearer(request, optional=True)
    actor = local_identity(token, db) if token else None
    if (body.role != Role.EMPLOYEE and (not actor or actor['role'] != Role.ADMIN)) or (actor and actor['role'] != Role.ADMIN):
        deny(db, 'users', actor['id'] if actor else None, 'Only administrators can create privileged accounts or register on behalf of others')
    user = User(**body.model_dump(exclude={'password'}, mode='json'), password_hash=passwords.hash(body.password))
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, 'Username or email is already registered')
    audit(db, 'users', 'user_registered', actor['id'] if actor else user.id, f'User {user.id}')
    db.commit()
    return user


@app.post(BASE+'/login', response_model=TokenView, dependencies=[Depends(limit_authentication)], tags=['Authentication'], summary='Log in with username or email')
def login(body: Login, db=Depends(get_db)):
    identifier = body.identifier.lower()
    user = db.scalar(select(User).where((User.username == identifier) | (User.email == identifier)))
    valid = passwords.verify(body.password, user.password_hash if user else DUMMY_HASH)
    if not user or not valid or user.account_status != AccountStatus.ACTIVE:
        audit(db, 'users', 'login_failed', user.id if user else None, 'Invalid credentials or unavailable account', 'Warning')
        db.commit()
        raise HTTPException(401, 'Invalid credentials or unavailable account', headers={'WWW-Authenticate': 'Bearer'})
    user.last_login_at = now()
    audit(db, 'users', 'login_succeeded', user.id)
    db.commit()
    return {'access_token': make_token(user.id), 'token_type': 'bearer', 'expires_in': settings().token_minutes * 60}


@app.get(BASE, response_model=list[UserView], tags=['Users'], summary='List users (administrator or auditor)')
def users(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0), actor=Depends(require(Role.ADMIN, Role.AUDITOR)), db=Depends(get_db)):
    query = select(
        User.id, User.full_name, User.username, User.email, User.department,
        User.role, User.account_status, User.created_at, User.last_login_at,
    ).order_by(User.id).limit(limit).offset(offset)
    return db.execute(query).mappings().all()


@app.get(BASE+'/{username}', response_model=UserView, tags=['Users'], summary='Retrieve a user by username')
def by_username(username: str, actor=Depends(current_user), db=Depends(get_db)):
    user = db.scalar(select(User).where(User.username == username.lower()))
    if actor['role'] not in (Role.ADMIN, Role.AUDITOR) and not (actor['role'] == Role.EMPLOYEE and user and user.id == actor['id']):
        deny(db, 'users', actor['id'])
    if user is None:
        raise HTTPException(404, 'User not found')
    return user


@app.put(BASE+'/{user_id}', response_model=UserView, tags=['Users'], summary='Update a profile')
def update(user_id: int, body: ProfileUpdate, actor=Depends(current_user), db=Depends(get_db)):
    if actor['role'] != Role.ADMIN and not (actor['role'] == Role.EMPLOYEE and actor['id'] == user_id):
        deny(db, 'users', actor['id'])
    user = found(db, user_id)
    for name, value in body.model_dump(exclude_unset=True).items():
        setattr(user, name, value)
    audit(db, 'users', 'user_updated', actor['id'], f'User {user_id}')
    db.commit()
    return user


def protect_last_admin(db, user):
    if user.role == Role.ADMIN and user.account_status == AccountStatus.ACTIVE:
        # Lock administrator rows so concurrent demotions cannot remove the last admin.
        admins = db.scalars(select(User).where(User.role == Role.ADMIN, User.account_status == AccountStatus.ACTIVE).with_for_update()).all()
        if len(admins) <= 1:
            raise HTTPException(409, 'Cannot remove or disable the last active administrator')


@app.delete(BASE+'/{user_id}', status_code=204, tags=['Users'], summary='Delete an unreferenced user')
def delete(user_id: int, actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    user = found(db, user_id)
    protect_last_admin(db, user)
    db.delete(user)
    audit(db, 'users', 'user_deleted', actor['id'] if user_id != actor['id'] else None, f'User {user_id}')
    db.commit()
    return Response(status_code=204)


@app.put(BASE+'/{user_id}/role', response_model=UserView, tags=['Administration'], summary='Assign or change a user role')
def change_role(user_id: int, body: RoleUpdate, actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    user = found(db, user_id)
    if body.role != Role.ADMIN:
        protect_last_admin(db, user)
    user.role = body.role.value
    audit(db, 'users', 'role_updated', actor['id'], f'User {user_id}: {body.role.value}')
    db.commit()
    return user


@app.delete(BASE+'/{user_id}/role', response_model=UserView, tags=['Administration'], summary='Remove a privileged role (revert to employee)')
def remove_role(user_id: int, actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    return change_role(user_id, RoleUpdate(role=Role.EMPLOYEE), actor, db)


@app.put(BASE+'/{user_id}/status', response_model=UserView, tags=['Administration'], summary='Activate, deactivate, or suspend an account')
def change_status(user_id: int, body: StateUpdate, actor=Depends(require(Role.ADMIN)), db=Depends(get_db)):
    user = found(db, user_id)
    if body.account_status != AccountStatus.ACTIVE:
        protect_last_admin(db, user)
    user.account_status = body.account_status.value
    audit(db, 'users', 'account_status_updated', actor['id'], f'User {user_id}: {body.account_status.value}')
    db.commit()
    return user


@app.get(BASE+'/{user_id}/permissions', response_model=PermissionView, tags=['Administration'], summary='View a user role and permissions')
def user_permissions(user_id: int, actor=Depends(require(Role.ADMIN, Role.AUDITOR)), db=Depends(get_db)):
    from shared.permissions import PERMISSIONS
    user = found(db, user_id)
    return {'user_id': user.id, 'role': user.role, 'permissions': PERMISSIONS[user.role]}

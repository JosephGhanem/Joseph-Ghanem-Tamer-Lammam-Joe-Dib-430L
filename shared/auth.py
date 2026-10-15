from fastapi import Depends, HTTPException, Request
from shared.clients import internal_get
from shared.config import settings
from shared.db import get_db
from shared.events import audit
from shared.models import Role, User
from shared.security import bearer, token_subject


def deny(db, service, actor_id=None, message='Permission denied'):
    audit(db, service, 'permission_denied', actor_id, message, 'Warning')
    db.commit()
    raise HTTPException(403, message)


def local_identity(token, db):
    user = db.get(User, token_subject(token))
    if user is None or user.account_status != 'Active':
        raise HTTPException(401, 'Account is unavailable or inactive')
    return {'id': user.id, 'role': user.role, 'account_status': user.account_status}


def current_user(request: Request, db=Depends(get_db)):
    token = bearer(request)
    if request.app.state.service == 'users':
        return local_identity(token, db)
    # Other services delegate current account/role checks to the identity API.
    user = internal_get(settings().users_url, '/identity', token=token)
    return user


def require(*roles):
    def dependency(request: Request, user=Depends(current_user), db=Depends(get_db)):
        if user['role'] not in [r.value if isinstance(r, Role) else r for r in roles]:
            deny(db, request.app.state.service, user['id'])
        return user
    return dependency

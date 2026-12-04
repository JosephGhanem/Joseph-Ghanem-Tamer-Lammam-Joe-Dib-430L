import logging

from fastapi import Request
from starlette.exceptions import HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError, TimeoutError
from shared.events import audit


def audit_session():
    # Pure validation examples also use these error responses. Initialize the
    # database only when a protected service actually needs to log a denial.
    from shared.db import SessionLocal
    return SessionLocal()


def install_errors(app, *, sprint2=False, validation_status=422):
    @app.exception_handler(HTTPException)
    async def http_error(request, exc):
        # Login records its own login_failed event, including a known actor.
        # All other authentication failures need an event at the rejecting
        # service boundary. Never persist credentials or untrusted input.
        route = request.scope.get('route')
        is_login = getattr(route, 'path', '').endswith('/users/login')
        if exc.status_code == 401 and not is_login:
            try:
                with audit_session() as db:
                    audit(db, request.app.state.service, 'authentication_rejected',
                          None, 'Protected request rejected: invalid or missing authentication',
                          'Warning')
                    db.commit()
            except SQLAlchemyError:
                return JSONResponse(status_code=503, content={
                    'status': 'error', 'message': 'Security logging is unavailable'})
        return JSONResponse(status_code=exc.status_code, content={'status': 'error', 'message': str(exc.detail)}, headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        # Avoid echoing submitted passwords, tokens, or arbitrary raw input.
        if sprint2 and any(error['type'] == 'json_invalid' for error in exc.errors()):
            return JSONResponse(status_code=400, content={'status': 'error', 'message': 'Malformed JSON request'})
        errors = [{'field': '.'.join(str(p) for p in e['loc']), 'message': e['msg']} for e in exc.errors()]
        return JSONResponse(status_code=validation_status, content={'status': 'error', 'message': 'Request validation failed', 'errors': errors})

    @app.exception_handler(IntegrityError)
    async def integrity_error(request, exc):
        return JSONResponse(status_code=409, content={'status': 'error', 'message': 'Conflicting or referenced record; check uniqueness and relationships'})

    @app.exception_handler(SQLAlchemyError)
    async def database_error(request, exc):
        if sprint2 and not isinstance(exc, (OperationalError, TimeoutError)) and not getattr(exc, 'connection_invalidated', False):
            return internal_error(request, exc)
        return JSONResponse(status_code=503, content={'status': 'error', 'message': 'Database operation is unavailable'})

    def internal_error(request, exc):
        logging.getLogger(__name__).error(
            '%s failed with %s', request.app.state.service, type(exc).__name__
        )
        return JSONResponse(status_code=500, content={'status': 'error', 'message': 'Internal server error'})

    if sprint2 or validation_status != 422:
        app.add_exception_handler(Exception, internal_error)

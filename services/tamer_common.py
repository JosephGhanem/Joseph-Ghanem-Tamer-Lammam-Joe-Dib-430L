"""Tamer service setup using the team's authentication and error conventions."""
from fastapi import Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException

from shared.app import application as shared_application
from shared.db import SessionLocal
from shared.events import audit

PREFIX = '/Tamer-Lammam'


def application(service, title):
    app = shared_application(service, 'Tamer Lammam — ' + title, prefix=PREFIX)
    original_handler = app.exception_handlers[HTTPException]

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc):
        # Shared require() already logs role denials; record missing/invalid
        # authentication too, without persisting tokens or untrusted input.
        if exc.status_code == 401:
            try:
                with SessionLocal() as db:
                    audit(db, service, 'authentication_rejected', None,
                          'Protected request rejected: invalid or missing authentication', 'Warning')
                    db.commit()
            except SQLAlchemyError:
                return JSONResponse(status_code=503,content={'status':'error','message':'Security logging is unavailable'})
        return await original_handler(request, exc)

    return app

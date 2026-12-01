from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from sqlalchemy import text
from shared.config import PREFIX
from shared.db import SessionLocal
from shared.errors import install_errors


def application(service, title, prefix=PREFIX, *, validation_status=422):
    app = FastAPI(title=title, version='1.0.0', docs_url=prefix+'/docs', redoc_url=None, openapi_url=prefix+'/openapi.json')
    app.state.service = service
    install_errors(app, validation_status=validation_status)

    @app.get(prefix+'/health', tags=['Operations'])
    def health():
        try:
            with SessionLocal() as db:
                db.execute(text('SELECT 1'))
        except Exception:
            from fastapi import HTTPException
            raise HTTPException(503, 'Database is unavailable')
        return {'status': 'ok', 'service': service}

    def openapi():
        if app.openapi_schema:
            return app.openapi_schema
        schema = get_openapi(title=title, version='1.0.0', routes=app.routes)
        schema.setdefault('components', {}).setdefault('securitySchemes', {})['BearerAuth'] = {'type': 'http', 'scheme': 'bearer', 'bearerFormat': 'JWT'}
        schema['components']['schemas']['APIError'] = {'type': 'object', 'required': ['status', 'message'], 'properties': {'status': {'type':'string', 'enum':['error']}, 'message': {'type':'string'}, 'errors': {'type':'array', 'items': {'type':'object', 'properties': {'field': {'type':'string'}, 'message': {'type':'string'}}}}}}
        for path, methods in schema['paths'].items():
            for operation in methods.values():
                if isinstance(operation, dict):
                    errors = [('401','Authentication required or invalid'),('403','Permission denied'),('404','Record not found'),('409','Conflict or invalid transition'),(str(validation_status),'Input validation failed'),('503','Dependency unavailable')]
                    if validation_status == 400:
                        operation['responses'].pop('422', None)
                        errors.append(('500', 'Unexpected server error'))
                    for code, description in errors:
                        operation['responses'][code] = {'description':description, 'content':{'application/json': {'schema':{'$ref':'#/components/schemas/APIError'}}}}
                    if not path.endswith(('/health', '/users/login', '/users/register')):
                        operation['security'] = [{'BearerAuth': []}]
        app.openapi_schema = schema
        return schema
    app.openapi = openapi
    return app

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from sqlalchemy import text
from shared.config import PREFIX
from shared.db import SessionLocal
from shared.errors import install_errors


def application(service, title, prefix=PREFIX, *, sprint2=False, validation_status=422):
    app = FastAPI(title=title, version='1.0.0', docs_url=prefix+'/docs', redoc_url=None, openapi_url=prefix+'/openapi.json')
    app.state.service = service
    install_errors(app, sprint2=sprint2, validation_status=validation_status)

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
                    for code, description in [('401','Authentication required or invalid'),('403','Permission denied'),('404','Record not found'),('409','Conflict or invalid transition'),('422','Input validation failed'),('503','Dependency unavailable')]:
                        operation['responses'][code] = {'description':description, 'content':{'application/json': {'schema':{'$ref':'#/components/schemas/APIError'}}}}
                    if validation_status != 422:
                        operation['responses'][str(validation_status)] = operation['responses'].pop('422')
                    if sprint2 or validation_status != 422:
                        codes = {500: 'Internal server error'}
                        if sprint2:
                            codes[400] = 'Malformed request'
                        if sprint2 and path.endswith(('/users/login', '/users/register')):
                            codes[429] = 'Too many authentication requests'
                        for code, description in codes.items():
                            operation['responses'].setdefault(str(code), {
                                'description': description,
                                'content': {'application/json': {'schema': {'$ref': '#/components/schemas/APIError'}}},
                            })
                    if not path.endswith(('/health', '/ready', '/users/login', '/users/register')):
                        operation['security'] = [{'BearerAuth': []}]
        app.openapi_schema = schema
        return schema
    app.openapi = openapi
    return app

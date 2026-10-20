"""Generate a compact human API reference from the implemented schemas."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def kind(schema):
    if '$ref' in schema:
        return schema['$ref'].split('/')[-1]
    if 'anyOf' in schema:
        return ' / '.join(kind(item) for item in schema['anyOf'])
    if schema.get('type')=='array':
        return 'array of '+kind(schema['items'])
    return schema.get('format',schema.get('type','object'))


def main():
    lines=['# API reference (Joseph Ghanem)','', 'All routes below use the full-name prefix. Base URLs are Users `http://127.0.0.1:8001`, Assets `http://127.0.0.1:8002`, Incidents `http://127.0.0.1:8003`. Internal service endpoints are documented separately in the integration contracts.', '', 'Except registration, login, and health, send `Authorization: Bearer <access_token>`. Public registration is restricted to employees; administrators can send their token to create privileged accounts. Lists support limit (1–200, default 50) and offset (default 0).', '', 'Errors use `{"status":"error","message":"..."}` with optional validation `errors` containing field/message pairs. Codes: 401 unauthenticated or inactive, 403 denied, 404 missing record, 409 uniqueness/reference/lifecycle conflict, 422 invalid request, 503 unavailable dependency. Passwords and tokens are never echoed in validation errors.', '', 'Role and ownership rules are in the implementation report. The Postman collection supplies runnable requests and expected-status assertions. OpenAPI JSON snapshots supply machine-readable constraints and response schemas.', '']
    for service in ['users','assets','incidents']:
        schema=json.loads((ROOT/'docs'/f'openapi-{service}.json').read_text())
        lines+=['## '+schema['info']['title'],'','| Method | Endpoint | Purpose | Request / success response |','| --- | --- | --- | --- |']
        for path, methods in schema['paths'].items():
            for method, operation in methods.items():
                body=operation.get('requestBody',{}).get('content',{}).get('application/json',{}).get('schema',{})
                responses=operation['responses']
                success=[code for code in responses if code.startswith('2')][0]
                response=responses[success].get('content',{}).get('application/json',{}).get('schema',{})
                lines.append(f'| {method.upper()} | `{path}` | {operation.get("summary","")} | {kind(body) if body else "none"} → {success} {kind(response) if response else "no body"} |')
                params=operation.get('parameters',[])
                if params:
                    lines.append('| | | Parameters: '+', '.join(f'{p["name"]} ({p["in"]}, {kind(p["schema"])})' for p in params)+' | |')
        lines+=['','### Schemas','']
        for name, model in schema['components']['schemas'].items():
            if name in ['HTTPValidationError','ValidationError','APIError']:
                continue
            if 'enum' in model:
                lines += ['**'+name+'**: '+', '.join('`'+str(value)+'`' for value in model['enum'])+'.','']
                continue
            properties=model.get('properties',{})
            if not properties:
                continue
            lines+=['**'+name+'**','','| Field | Type | Required | Constraints / notes |','| --- | --- | --- | --- |']
            for field, value in properties.items():
                constraints=[f'{key}={value[key]}' for key in ['minLength','maxLength','minimum','maximum','exclusiveMinimum','pattern','default'] if key in value]
                if value.get('description'):
                    constraints.append(value['description'])
                lines.append(f'| {field} | {kind(value)} | {"yes" if field in model.get("required",[]) else "no"} | {"; ".join(constraints)} |')
            lines.append('')
    (ROOT/'docs/api-reference.md').write_text('\n'.join(lines).rstrip()+'\n')


if __name__=='__main__':
    main()

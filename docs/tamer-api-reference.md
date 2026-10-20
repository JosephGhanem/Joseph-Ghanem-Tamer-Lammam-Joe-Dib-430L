# API reference (Tamer Lammam)

Generated from the actual applications. Every protected operation authenticates through Joseph’s identity service. See [implementation and review notes](tamer-implementation.md) for role matrices, fields, decisions, evidence, and remaining integration work.

## Threats

Full request and response schemas: [OpenAPI JSON](openapi-tamer-threats.json).

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/Tamer-Lammam/health` | Health |
| POST | `/Tamer-Lammam/threats` | Create a unique threat indicator |
| GET | `/Tamer-Lammam/threats` | List threat indicators |
| GET | `/Tamer-Lammam/threats/search` | Search threats using combined filters |
| GET | `/Tamer-Lammam/threats/{threat_id}` | Retrieve a threat indicator |
| PUT | `/Tamer-Lammam/threats/{threat_id}` | Update threat description, severity, or source |
| DELETE | `/Tamer-Lammam/threats/{threat_id}` | Delete a threat indicator |

## Logs

Full request and response schemas: [OpenAPI JSON](openapi-tamer-logs.json).

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/Tamer-Lammam/health` | Health |
| POST | `/Tamer-Lammam/logs` | Record an immutable audit event; service delivery requires a retry key |
| GET | `/Tamer-Lammam/logs` | List security audit records |
| GET | `/Tamer-Lammam/logs/search` | Search logs by user, UTC date, action, severity, and service |
| GET | `/Tamer-Lammam/logs/user/{user_id}` | Retrieve one existing user’s audit records |
| GET | `/Tamer-Lammam/logs/{log_id}` | Retrieve an audit record |
| DELETE | `/Tamer-Lammam/logs/{log_id}` | Administrator deletion; original receipt is retained |

## Reports

Full request and response schemas: [OpenAPI JSON](openapi-tamer-reports.json).

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/Tamer-Lammam/health` | Health |
| GET | `/Tamer-Lammam/reports/summary` | Summarize users, assets, incidents, threats, and recent activity |
| GET | `/Tamer-Lammam/reports/incidents` | Count incidents by severity and status |
| GET | `/Tamer-Lammam/reports/assets` | Count assets by type and criticality |
| GET | `/Tamer-Lammam/reports/threats` | Count threats by type and severity; include ten most recent |
| GET | `/Tamer-Lammam/reports/vulnerabilities` | Count actual vulnerabilities; fail explicitly if source is unavailable |
| GET | `/Tamer-Lammam/reports/activity` | Summarize actual audit actions and successful/failed login attempts |

## Errors and bodies

Bodies are JSON. Unknown fields, missing required fields, invalid enums, and invalid formats return 422. Errors use `{"status":"error","message":"..."}` with field errors for Pydantic validation. Protected endpoints can return 401; permission violations return 403; missing records return 404; duplicate indicators/retry-key conflicts or referenced deletions return 409; unavailable dependencies return 503. Audit updates return 405 because no update route exists.

Create/update examples and expected responses are exercised by [the Postman collection](../postman/Tamer-Lammam.postman_collection.json). Full parameter definitions, body fields, response types, pagination constraints, and per-operation error responses are in the linked OpenAPI schemas.

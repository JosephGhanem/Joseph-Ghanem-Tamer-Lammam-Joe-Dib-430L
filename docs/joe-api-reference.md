# API reference (Joe Dib)

All routes start with `/Joe-Dib`. Authentication delegates JWT and active-role checks to Joseph’s identity API. JSON input rejects unknown fields, blank required strings, invalid enums, and explicit null updates. Errors use `{"status":"error","message":"..."}`; 401 authentication, 403 permission/scope, 404 missing record, 409 relationship/order/lifecycle conflict, 422 validation, 503 unavailable dependency. Lists use `limit` (1–200, default 50) and `offset` (default 0).

OpenAPI JSON files beside this document define every request and response field. See [implementation notes](joe-implementation.md) for permissions and workflow decisions.

## Register an asset vulnerability

`POST /Joe-Dib/vulnerabilities`

JSON body: `title` (required), `description` (required), `cve_identifier` (required), `cvss_score` (required), `severity` (required), `asset_id` (required), `discovery_source` (required).

Success: HTTP 201. Response schema and field types: [OpenAPI](openapi-joe-vulnerabilities.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## List vulnerabilities with pagination

`GET /Joe-Dib/vulnerabilities`

Parameters: `limit` (query), `offset` (query).

Success: HTTP 200. Response schema and field types: [OpenAPI](openapi-joe-vulnerabilities.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## Search by CVE, severity, asset, and remediation status

`GET /Joe-Dib/vulnerabilities/search`

Parameters: `cve_identifier` (query), `severity` (query), `asset_id` (query), `status` (query), `limit` (query), `offset` (query).

Success: HTTP 200. Response schema and field types: [OpenAPI](openapi-joe-vulnerabilities.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## Retrieve a vulnerability

`GET /Joe-Dib/vulnerabilities/{vulnerability_id}`

Parameters: `vulnerability_id` (path).

Success: HTTP 200. Response schema and field types: [OpenAPI](openapi-joe-vulnerabilities.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## Update details or advance one remediation step

`PUT /Joe-Dib/vulnerabilities/{vulnerability_id}`

Parameters: `vulnerability_id` (path).

JSON body: `description` (optional), `cvss_score` (optional), `severity` (optional), `status` (optional), `resolved_at` (optional).

Success: HTTP 200. Response schema and field types: [OpenAPI](openapi-joe-vulnerabilities.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## Administrator deletion of a vulnerability

`DELETE /Joe-Dib/vulnerabilities/{vulnerability_id}`

Parameters: `vulnerability_id` (path).

Success: HTTP 204. Response schema and field types: [OpenAPI](openapi-joe-vulnerabilities.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## Create a user notification; service retries require an idempotency key

`POST /Joe-Dib/notifications`

Parameters: `idempotency-key` (header).

JSON body: `user_id` (required), `title` (required), `message` (required), `notification_type` (required), `severity` (required).

Success: HTTP 201. Response schema and field types: [OpenAPI](openapi-joe-notifications.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## Search alerts; analysts are restricted to their own

`GET /Joe-Dib/notifications/search`

Parameters: `user_id` (query), `notification_type` (query), `severity` (query), `status` (query), `limit` (query), `offset` (query).

Success: HTTP 200. Response schema and field types: [OpenAPI](openapi-joe-notifications.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## List a user’s notifications with ownership checks

`GET /Joe-Dib/notifications/user/{user_id}`

Parameters: `user_id` (path), `limit` (query), `offset` (query).

Success: HTTP 200. Response schema and field types: [OpenAPI](openapi-joe-notifications.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## Retrieve a notification visible to the caller

`GET /Joe-Dib/notifications/{notification_id}`

Parameters: `notification_id` (path).

Success: HTTP 200. Response schema and field types: [OpenAPI](openapi-joe-notifications.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## Administrator deletion; delivery receipt is retained

`DELETE /Joe-Dib/notifications/{notification_id}`

Parameters: `notification_id` (path).

Success: HTTP 204. Response schema and field types: [OpenAPI](openapi-joe-notifications.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## Mark a notification read; repeat calls preserve the first read time

`PUT /Joe-Dib/notifications/{notification_id}/read`

Parameters: `notification_id` (path).

Success: HTTP 200. Response schema and field types: [OpenAPI](openapi-joe-notifications.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## Create an incident response playbook

`POST /Joe-Dib/playbooks`

JSON body: `name` (required), `description` (required), `incident_category` (required), `severity` (required).

Success: HTTP 201. Response schema and field types: [OpenAPI](openapi-joe-playbooks.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## List response playbooks

`GET /Joe-Dib/playbooks`

Parameters: `limit` (query), `offset` (query).

Success: HTTP 200. Response schema and field types: [OpenAPI](openapi-joe-playbooks.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## Retrieve ordered actions, execution history, and completion totals

`GET /Joe-Dib/playbooks/{playbook_id}`

Parameters: `playbook_id` (path).

Success: HTTP 200. Response schema and field types: [OpenAPI](openapi-joe-playbooks.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## Delete a playbook and actions while retaining execution history

`DELETE /Joe-Dib/playbooks/{playbook_id}`

Parameters: `playbook_id` (path).

Success: HTTP 204. Response schema and field types: [OpenAPI](openapi-joe-playbooks.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## Append the next ordered action to a playbook

`POST /Joe-Dib/playbooks/{playbook_id}/actions`

Parameters: `playbook_id` (path).

JSON body: `description` (required), `step_number` (required), `assigned_user_id` (optional).

Success: HTTP 201. Response schema and field types: [OpenAPI](openapi-joe-playbooks.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

## Assign an action or advance Pending → In Progress → Completed

`PUT /Joe-Dib/actions/{action_id}/status`

Parameters: `action_id` (path).

JSON body: `status` (optional), `assigned_user_id` (optional), `completed_at` (optional).

Success: HTTP 200. Response schema and field types: [OpenAPI](openapi-joe-playbooks.json). Errors: 401, 403, 404, 409, 422, 503 as applicable. Purpose and executable request examples are also included in the Postman collection.

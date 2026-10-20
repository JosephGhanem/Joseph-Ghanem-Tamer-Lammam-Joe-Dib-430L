# Implementation report (Joseph Ghanem)

## Scope and attribution (Joseph Ghanem)

This personal group project uses the supplied security-management specification as a functional reference. Joseph owns Users and Identity, Assets, and Incidents. Their implementations, tests, scripts, and documentation were generated with Codex assistance at Joseph's request. Tamer and Joe own the other six services; their exact allocation remains a team decision. No teammate backend is implemented here.

## Users and Identity (Joseph Ghanem)

The service stores profile information, normalized unique usernames/emails, Argon2 password hashes, department, role, account status, creation time, and last-login time. Registration validates fields and prevents public callers from assigning themselves privileged roles. An administrator can create privileged users. The first administrator is created using a local interactive CLI with hidden password input; optional demo seeding generates random local-only credentials.

Login accepts username or email and verifies the password hash. Unknown users still perform a dummy hash check. Failed and unavailable-account logins use the same generic 401 error. Successful login updates last_login_at and issues a signed token with an expiry, subject, issuer, audience, and issue time. Account states are Active, Inactive, and Suspended; only Active users authenticate. Admin operations assign/remove roles, change account status, and retrieve permissions. The last active administrator cannot be disabled, demoted, or deleted.

Profile updates support name, email, and department. Employees can read/update their own profiles. Administrators manage users; auditors can read users and permissions; analysts have no user-management access. API responses exclude passwords and password hashes. Duplicate username/email returns 409. A user referenced by an asset, incident, or note cannot be deleted.

## Asset Management (Joseph Ghanem)

Assets store name, validated type, canonical IPv4/IPv6 address, operating system, department, owner, location, criticality, and status. Types are Server, Workstation, Database, Application, Network Device, Cloud Resource. Criticality is Low/Medium/High/Critical; status is Active/Inactive/Under Maintenance. Owner existence is checked through the identity API and protected by a database foreign key.

Administrators create/update/delete assets; administrators and auditors list/read/search assets. Analysts can read/search only assets associated with assigned incidents, enforced through the incident API. Employees cannot access organizational asset APIs. Search combines name, type, IP, department, and criticality filters. Name filtering escapes wildcard characters and uses ORM parameters. Static `/assets/search` precedes the dynamic ID route. History records creation/update/deletion snapshots. Referenced asset deletion returns 409; unreferenced deletion returns 204 and retains history.

## Incident Management (Joseph Ghanem)

Reporting stores title, description, category, severity, reporter, affected asset, assignment, lifecycle status, creation and resolution times. Employees can report only as themselves and view only their submitted incidents. Administrators can report on behalf of a valid user. Identity and asset references are checked over HTTP before creation. Analysts see assigned incidents; administrators/auditors see all.

Administrator assignment checks that the incident exists and the assignee is an active analyst. A changed assignment records an audit event and notification payload transactionally. Repeating the same assignment is a no-op. Invalid/nonanalyst assignment is rejected.

Only the following lifecycle is accepted:

```mermaid
stateDiagram-v2
    [*] --> Open
    Open --> UnderInvestigation
    UnderInvestigation --> Mitigated
    Mitigated --> Resolved
    Resolved --> Closed
```

An analyst must be assigned before investigation begins. Administrators or the assigned analyst can advance exactly one step. Resolution records the UTC timestamp. Closed incidents cannot be reopened, reassigned, or receive notes. Notes store the authenticated author ID, incident ID, content, and creation timestamp. Administrators are also permitted to add notes, following the service permission matrix in the reference; the stored field remains named analyst_id for compatibility.

## API and database reference (Joseph Ghanem)

See `api-reference.md`, three OpenAPI snapshots, the Postman collection, `architecture.md`, and `database-schema.sql` for endpoints, fields, request/response models, tables, constraints, and relationships. The implementation has the 18 baseline domain endpoints plus role/status/permission operations, asset history, health endpoints, and hidden service-authenticated lookup APIs.

Example request bodies below are illustrative, not execution evidence. IDs must refer to actual local records:

```json
{"identifier":"demo_admin","password":"<your generated local password>"}
```

```json
{"name":"Example server","asset_type":"Server","ip_address":"192.0.2.10","department":"IT","owner_id":3,"criticality":"High"}
```

```json
{"title":"Suspicious access","description":"Investigate repeated login failures","category":"Unauthorized access","severity":"High","reporter_id":3,"asset_id":1}
```

A successful create returns the persisted resource with its ID and generated/default fields. Login returns access_token, token_type, expires_in. Deletion returns 204 with no body. Validation errors use a consistent error envelope and never echo raw submitted passwords. Missing authentication returns 401, role/ownership violations 403, missing records 404, conflicts/invalid lifecycle changes 409, invalid input 422, and unavailable dependencies 503.

## Integration (Joseph Ghanem)

Assets and Incidents obtain current identity through Users over HTTP. Reference validation and related-asset authorization also use API calls. The shared database enforces referential integrity. Writes and security events commit together in a transactional integration outbox. The worker authenticates to external audit/notification APIs with a service key and stable idempotency key. No external URLs are configured yet; delivery remains pending rather than being reported as completed. See `integration-contracts.md` for payloads and retry semantics.

## Actual verification (Joseph Ghanem)

Local verification completed on 15 October 2026:

| Check | Actual result |
| --- | --- |
| Dependency consistency | `python -m pip check`: passed |
| Schema upgrade and model drift | Alembic upgrade/check: passed |
| Migration rollback/re-upgrade | Passed in a disposable PostgreSQL database |
| Automated service/integration suite | 34 passed; one Starlette TestClient deprecation warning |
| Live HTTP smoke | 26 requests passed across three processes |
| Postman collection via Newman | 63 requests, 63 expected-status assertions, zero failures |
| Live Swagger screenshot sequence | 33 requests passed and 33 genuine response screenshots captured |
| External audit/notification delivery | Not configured; events retained pending |

The automated suite covers hashed registration, duplicate usernames/email, invalid fields, privileged-registration rejection, login by username/email, invalid/expired/wrong-audience/wrong-issuer tokens, inactive/suspended accounts, immediate role revocation, last-admin protection, profile ownership, asset validation/search/history, related-asset scope, foreign-key deletion conflicts, incident ownership, active-analyst assignment, full lifecycle, notes, service outages, outbox retries/idempotency, and an unconfigured target not starving a configured target.

Tests use a disposable PostgreSQL database, not SQLite. Selected service-to-service client and external delivery tests explicitly mock transport; they do not claim real external audit/notification execution. The smoke and Newman runs use actual localhost HTTP between all three running services. Synthetic records remain in the local development database. Sanitized execution summaries are under `docs/evidence/`; full Newman output and generated credentials remain ignored under `_local/` because full output includes tokens/passwords.

Postman desktop is not installed; the screenshot gallery instead contains 33 genuine Swagger UI execution captures. VS Code does not expose the built-in ChatGPT browser, so the capture script uses a separate temporary Chrome profile. The screenshots crop the actual Request URL and Server response areas without editing the rendered content; curl authorization headers and the successful-login token body stay outside the crop. Captions and manifest metadata identify Joseph Ghanem, the operation, role, route, status, and capture time. See `evidence/screenshots/README.md`. PostgreSQL CI passed for backend commit `9b60d6e`; subsequent PR check status is available on GitHub.

## GitHub handoff (Joseph Ghanem)

The private repository is https://github.com/JosephGhanem/Joseph-Ghanem-Tamer-Lammam-Joe-Dib-430L. Joseph works on joseph-services; teammates have their own branches and received write invitations. Changes are reviewed through PR #1. Main branch protection was rejected by GitHub's current private-repository plan restriction, so review is procedural. No force pushes or teammate branch overwrites are used. Generated code authorship is disclosed in `contributions.md`.

## Remaining group work (Joseph Ghanem)

Tamer/Joe implement their six services and agree their route prefixes and ownership allocation. They must confirm the proposed external payloads and idempotency behavior, configure shared credentials privately, merge coordinated migrations, and run cross-service group tests. The local backend is development software; deploying it publicly requires the operational controls described in the README. No frontend is included.

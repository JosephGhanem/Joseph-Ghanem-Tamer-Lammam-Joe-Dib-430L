# Services 4–6 implementation guide (Tamer Lammam)

Source: `Final Project Fall 2026-2027-Sprint 1.docx`, provided by Tamer and reviewed on October 16, 2026. This is a requirements and learning guide, not a completed implementation or execution record. Tamer selected services 4–6 and explicitly confirmed guided implementation.

Current status is in [implementation and review notes](tamer-implementation.md): all 18 required handlers have successful live execution, including the report sourced from Joe’s completed vulnerability API. This plan remains a requirements reference. Tamer selected bare domains, MD5/SHA-1/SHA-256 hashes, and the service-specific matrices during the guided work.

## Working conventions

- Work on `tamer-services` in the existing shared repository.
- Use `/Tamer-Lammam` as the proposed full-name prefix for every service route, including the paths below. The assignment requires the full name but does not prescribe this exact spelling.
- Build independent FastAPI applications using Python, SQLAlchemy, Pydantic, and PostgreSQL. Joseph's existing commits through `44160f5` were brought into this branch without rewriting history. His shared schema and proposed interfaces are described in `docs/architecture.md` and `docs/integration-contracts.md`; use those as the base rather than inventing another identity system.
- Communicate between services through APIs. Reports must obtain real data from the relevant services, including Joe's vulnerability service.
- Implement in small student-reviewed steps. Tamer must understand, adapt, and demonstrate the work. Do not generate a completed submission on his behalf.

## Threat Intelligence

Required record: ID, threat type, threat value, description, severity level, source, and date added.

Types: IP Address, Domain, File Hash, Malware Signature, Other indicators. Severity: Low, Medium, High, Critical. Validate IP, domain, and file-hash formats according to type. Prevent duplicate `(threat type, threat value)` pairs, including under concurrent requests, with a database uniqueness constraint. Canonicalization rules and supported hash algorithms need agreement; the assignment does not specify them.

| Method | Base path | Permission stated in Service 4 |
| --- | --- | --- |
| POST | `/threats` | Administrator |
| GET | `/threats` | Administrator, Analyst, Auditor |
| GET | `/threats/{id}` | Administrator, Analyst, Auditor |
| GET | `/threats/search` | Administrator, Analyst; Auditor permission conflicts with general role list |
| PUT | `/threats/{id}` | Administrator |
| DELETE | `/threats/{id}` | Administrator |

Regular employees have no access. Search supports type, value, severity, and source. The update API lists description, severity, and source as mutable fields. Register `/threats/search` before `/threats/{id}`.

Evidence: create multiple indicators, show database rows, explain types and severities, list and retrieve records, test missing IDs, demonstrate several searches, capture before/after updates, and demonstrate allowed and denied deletion. Also test duplicate indicators, invalid formats, missing fields, invalid severity, and authentication failures.

## Security Audit Logging

Required record: ID, user ID, action performed, description, timestamp, severity level, and related service. Severity: Information, Warning, Error, Critical. User ID has a foreign-key relationship to Users.

| Method | Base path | Permission stated in Service 5 |
| --- | --- | --- |
| POST | `/logs` | Administrator; automatic service callers need a separate agreed contract |
| GET | `/logs` | Administrator, Auditor |
| GET | `/logs/{id}` | Administrator, Auditor, Analyst |
| GET | `/logs/search` | Administrator, Auditor; Analyst is listed in the matrix but omitted from the endpoint description |
| DELETE | `/logs/{id}` | Administrator |
| GET | `/logs/user/{user_id}` | Administrator, Auditor |

Regular employees have no access. Search supports user, date, action, severity, and related service. Register static search routes before dynamic ID routes.

Automatically log successful and failed login, user creation and deletion, role changes, unauthorized access attempts, and data modifications. The service description also explicitly names incident creation/updates, asset modifications, threat changes, and permission changes.

Preserve original log information: no update API, and protect against modification at the persistence layer. The assignment explicitly permits administrator deletion; immutability must not accidentally remove that required operation.

Integration questions requiring agreement:

- Authenticate event-producing services without granting ordinary users permission to forge log records.
- Agree event names, actor identity, payload, UTC timestamps, and related-service identifiers.
- Represent failed authentication when no existing user can be identified, while preserving the required Users relationship where applicable.
- Preserve historical logs when a user is deleted; decide the foreign-key deletion policy.
- Agree delivery, retry, duplicate prevention, and behavior when logging is unavailable. Avoid recursive logging of the audit ingestion operation.
- Resolve analyst search access with the instructor/team before finalizing the permission matrix.

Evidence: generate actual automatic events through the originating services, inspect database rows, list/retrieve/search logs, test invalid IDs, demonstrate administrator deletion and denied deletion, retrieve logs for multiple users, and show an existing user with no logs. Verify that updates are rejected and original values remain unchanged.

## Security Reports

All six endpoints allow Administrator and Auditor. Employees cannot access reports; analysts have no access unless explicitly authorized. No analyst exception has been agreed.

| Method | Base path | Required information |
| --- | --- | --- |
| GET | `/reports/summary` | Overview from actual system data; the document illustrates user/asset counts, open incidents, critical threats |
| GET | `/reports/incidents` | Total incidents, incidents by severity and status |
| GET | `/reports/assets` | Total assets, critical assets, assets by type |
| GET | `/reports/threats` | Total threats, threats by severity and type, recently added threats |
| GET | `/reports/vulnerabilities` | Total vulnerabilities, vulnerabilities by severity and status, critical vulnerabilities |
| GET | `/reports/activity` | Total user activities, login attempts, failed login attempts, most performed actions |

API dependencies: Joseph's Users, Assets, and Incidents; Tamer's Threat Intelligence and Audit Logging; Joe's Vulnerabilities. Agree URLs, authentication, response schemas, pagination, filtering, and time-window definitions. Aggregation must include every relevant page. Define whether login attempts include both successful and failed events. Define recent-threat ordering and limit.

Document how upstream failures affect reports. Do not turn an unavailable source into a fabricated zero or present incomplete results as complete.

Evidence: execute every report against populated running services, compare statistics with actual stored records, explain aggregation, test denied access, and test empty datasets and unavailable dependencies. Examples in the assignment are illustrations, not test results.

## Shared requirements and remaining team decisions

- Authenticate protected requests and enforce permissions server-side. Log permission violations.
- Agree JWT/session validation with Joseph: identity, roles, account status, expiry, issuer/audience where used, and service authentication. Do not trust role values supplied by clients.
- Use the shared PostgreSQL database and Joseph's existing integer IDs, UTC timestamps, migration chain, and service-owned tables. Coordinate new migrations and foreign keys before defining Tamer's tables. Joseph's architecture proposes nullable log actors for unknown users; preserve actor history and agree user-deletion behavior.
- Validate required fields, empty requests, unexpected values, and type-specific formats. Use parameterized database operations.
- Agree consistent error bodies and status codes across services. The assignment illustrates `status` and `message`; concrete status codes and extra fields need a team convention.
- Document every endpoint's purpose, method, full-name route, parameters, request/response format, and errors. Export a described Postman collection.
- Use only actual running-system evidence. Screenshot captions identify Tamer Lammam and the API purpose. Code screenshots do not prove functionality.
- Contribute to the common report with Tamer's full name beside his section titles, database design, API explanations, validation/authentication evidence, Git history, references, and AI disclosure. Explain at least three APIs in the report.
- Team members must attend the required 30-minute CREATES session at least three days before the final deadline. No deadline is established in the reviewed text.

## Guided implementation sequence

1. Work through the IP-validation example and domain/hash exercises in `docs/tamer-learning-milestone.md`. Resolve remaining permission conflicts before treating them as settled requirements.
2. Establish the local environment and database connection. Implement and understand the threat schema and one create operation, then exercise it with valid and invalid input.
3. Extend threat CRUD/search and permissions in small increments, recording real Postman evidence.
4. Implement immutable audit storage and access controls, then integrate real events with Joseph and Joe using the agreed contract.
5. Build reports against actual service APIs and reconcile totals with stored data.
6. Export the collection, assemble evidence and report contributions, disclose AI assistance, and review changes before meaningful commits, pushes, and a PR for Joseph. Never force-push or change teammates' branches.

AI assistance for this guide: Codex extracted requirements from the supplied document, identified ambiguities, and drafted this learning plan. No backend implementation, tests, screenshots, or student-authored code are claimed by this document.

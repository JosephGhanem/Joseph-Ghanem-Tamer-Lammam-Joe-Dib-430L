# Functional reference and design decisions

Source reviewed: `Final Project Fall 2026-2027-Sprint 1.docx`, supplied from Joseph's Downloads folder. Section labels below refer to this document. The current scope is a personal group project. This document records the supplied functional baseline and the decisions applied to Joseph’s three services.

## Reference-wide requirements

- Overview / Service Development: nine independent backend services, three complete services per student, communicating through API calls; frontend unnecessary.
- Overview / Note: every API route must include its responsible student's full name. Implemented Joseph prefix: `/Joseph-Ghanem`. Joseph authorized proceeding with this convention.
- Overview / Note and Final Report: real execution evidence only; screenshot captions identify full student name and API purpose; report titles identify the responsible student in parentheses.
- Database Design: primary keys, foreign keys, sample data, schema diagram, and real database evidence.
- API Documentation: document every API, error responses, and request/response bodies; export a Postman collection and explain at least three APIs in the report.
- Authentication / Validation / Errors: authenticate protected calls, enforce roles and ownership, reject invalid input, and use consistent meaningful error responses. Permission violations must generate audit records.
- GitHub: regular meaningful commits, each member pushes their own work, genuine contribution history.
- Original document includes academic authorship rules; Joseph clarified this is a personal group project. AI assistance is disclosed in `docs/contributions.md`.
- CREATES coaching and university submission logistics from the original document are outside this personal-project scope.

## Joseph's required endpoints (source: Services 1–3)

Paths below are reference base paths; the implementation adds the `/Joseph-Ghanem` prefix.

| Service | Method | Path |
| --- | --- | --- |
| Users | POST | `/users/register` |
| Users | POST | `/users/login` |
| Users | PUT | `/users/{id}` |
| Users | DELETE | `/users/{id}` |
| Users | GET | `/users` |
| Users | GET | `/users/{username}` |
| Assets | POST | `/assets` |
| Assets | PUT | `/assets/{id}` |
| Assets | DELETE | `/assets/{id}` |
| Assets | GET | `/assets` |
| Assets | GET | `/assets/{id}` |
| Assets | GET | `/assets/search` |
| Incidents | POST | `/incidents` |
| Incidents | GET | `/incidents` |
| Incidents | GET | `/incidents/{id}` |
| Incidents | PUT | `/incidents/{id}/assign` |
| Incidents | PUT | `/incidents/{id}/status` |
| Incidents | POST | `/incidents/{id}/notes` |

Register the static asset search route before the dynamic ID route.

## Required records and validation

Users: ID, full name, unique username, email, hashed password, department, role, account status, created date, last login date. Account states: Active, Inactive, Suspended; inactive/suspended accounts cannot authenticate. Registration validates required fields, email, username uniqueness, and password requirements. Profile updates cover name, email, department.

Assets: ID, name, type, IP address, operating system when applicable, department, owner, location, criticality, status. Criticality: Low, Medium, High, Critical. Status: Active, Inactive, Under Maintenance. Validate asset type, IP, required fields, criticality and status. Search by name, type, IP, department, criticality. Relationships include owners, incidents, vulnerabilities.

Incidents: ID, title, description, category, severity, reporter, affected asset, assigned analyst, status, creation date, resolution date, investigation notes. Severity: Low, Medium, High, Critical. Enforce sequential Open → Under Investigation → Mitigated → Resolved → Closed transitions. Assignment verifies incident existence and analyst role, and records an audit event. Notes contain ID, incident ID, analyst ID, content, creation timestamp.

## Applied decisions

- Use the authorized full-name prefix `/Joseph-Ghanem` for Joseph’s routes.
- General role descriptions allow role assignment and account management beyond the six listed user APIs. Role, status, and permission endpoints supplement the six required user APIs; public registration rejects privileged roles.
- General permissions allow analysts to view assigned incidents and employees to view submitted incidents, while the service endpoint matrix limits the list endpoint to administrators/auditors. Lists are scoped to assigned incidents for analysts and submitted incidents for employees; admins/auditors can list all.
- Analysts may view related assets; the relationship constraint is enforced through the incident API.
- The database relationship section says an incident may affect an asset, while create-incident required information lists affected asset. Creation and storage both require the asset, following the required creation fields.
- Password policy, asset types, restricted deletion, administrator bootstrap, shared storage, service credentials, and outbox retries are documented in the README, architecture, and integration contracts.

## Evidence plan

For each endpoint, capture real Postman input/output and relevant database records as required in its Implementation Evidence Requirement. Include successful and failed login, duplicate username, unauthorized deletion/assignment, invalid IDs and input, asset search cases, and every incident lifecycle transition. Actual results are recorded in `docs/implementation-report.md`; raw local reports remain in ignored `_local/`.

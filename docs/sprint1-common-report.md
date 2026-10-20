PERSONAL GROUP PROJECT  /  BACKEND MILESTONE

 Security Incident Detection and Response Management

# Sprint 1 — Common Team Report

Joseph Ghanem  •  Tamer Lammam  •  Joe Dib

20 October 2026  |  Shared functional reference: supplied Sprint I document

Nine services. PostgreSQL persistence. Authenticated and role-scoped REST APIs. Real Postman execution and database evidence.

| Member | Owned services |
| --- | --- |
| Joseph Ghanem | Users and Identity; Assets; Incidents |
| Tamer Lammam | Threat Intelligence; Audit Logging; Reports |
| Joe Dib | Vulnerabilities; Notifications; Playbooks |

https://github.com/JosephGhanem/Joseph-Ghanem-Tamer-Lammam-Joe-Dib-430L

AI assistance is disclosed in Section 11. Service ownership identifies the agreed team split; it does not claim unaided authorship. This personal project does not claim completion of university attendance or submission logistics.

Evidence: 187 genuine Postman UI executions; three Newman collections; 147 tests and 10 subtests under UTC and Beirut database defaults; 68 live integration checks. Production deployment and the optional interface remain planned.

<!-- page -->

# 2. Contents (Joseph Ghanem; Tamer Lammam; Joe Dib)

| Section / responsibility | Page |
| --- | --- |
| 1. Title Page (Joseph Ghanem; Tamer Lammam; Joe Dib) | 1 |
| 2. Contents (Joseph Ghanem; Tamer Lammam; Joe Dib) | 2 |
| 3. Introduction (Joseph Ghanem; Tamer Lammam; Joe Dib) | 3 |
| 4. System Architecture (Joseph Ghanem; Tamer Lammam; Joe Dib) | 4 |
| 5. Implementation Details (Joseph Ghanem; Tamer Lammam; Joe Dib) | 5 |
| 6. Database Design (Joseph Ghanem; Tamer Lammam; Joe Dib) | 14 |
| 7. Error Handling and Validation (Joseph Ghanem; Tamer Lammam; Joe Dib) | 41 |
| 8. API Documentation (Joseph Ghanem; Tamer Lammam; Joe Dib) | 47 |
| 9. Authentication and Authorization (Joseph Ghanem; Tamer Lammam; Joe Dib) | 102 |
| 10. GitHub and Version Control (Joseph Ghanem; Tamer Lammam; Joe Dib) | 107 |
| 11. References and AI Assistance (Joseph Ghanem; Tamer Lammam; Joe Dib) | 111 |

Figures and route details are grouped under their responsible member. The complete 187-case gallery and raw SQL snapshots accompany this common report in docs/evidence/sprint1.

<!-- page -->

# 3. Introduction (Joseph Ghanem; Tamer Lammam; Joe Dib)

Cybersecurity teams need a consistent record of affected assets, incident investigation, threat indicators and remediation. This system connects those records with identity, audit history, notifications and response playbooks.

Sprint 1 delivers the backend functional baseline: all nine services, all 54 required APIs, relational persistence, request validation, access control, documentation and reproducible evidence. It does not include a frontend or a production deployment.

The principal objectives are traceable incident handling, controlled access to organizational information, correct record relationships, ordered remediation, immutable audit content and clear API error behavior.

## Seven-week delivery plan (Joseph Ghanem; Tamer Lammam; Joe Dib)

| Weeks | Sprint / acceptance | Status |
| --- | --- | --- |
| 1–2 | Sprint 1: complete backend and common evidence package | Implemented early |
| 3–4 | Sprint 2: optional interface and usability review | Planned |
| 5–6 | Sprint 3: deployment, HTTPS, secrets, monitoring, backup/load testing | Planned |
| 7 | Sprint 4: deployed acceptance, team walkthrough, release/handoff | Planned |

This is a proposed schedule, not a backdated work history. See docs/project-roadmap.md. Existing implementation and Git dates are preserved.

<!-- page -->

# 4. System Architecture (Joseph Ghanem; Tamer Lammam; Joe Dib)

Figure 1. Joseph Ghanem; Tamer Lammam; Joe Dib — architecture design diagram

![Joseph Ghanem; Tamer Lammam; Joe Dib — architecture design diagram](evidence/sprint1/diagrams/architecture.png)

Each service is an independent FastAPI process. Domain services use HTTP to verify current identity and related records; reports read through owning APIs. Tables share one PostgreSQL database so physical foreign keys enforce cross-service relationships. Each service owns its writes.

Domain changes and outgoing audit/notification events commit together. A worker retries pending outbox events over authenticated HTTP. Idempotency keys prevent duplicate receiving records. Logs/receipt histories retain original information after permitted domain deletions.

Local defaults use ports 8001–8009 in the ownership order shown. The evidence run uses disposable localhost ports, random synthetic credentials and an isolated database. Its processes/database are removed after capture; shared figures exclude secrets.

<!-- page -->

# 5. Implementation Details (Joseph Ghanem; Tamer Lammam; Joe Dib)

## 1. Users and Identity (Joseph Ghanem)

Account registration, sign-in, profile and role management. Public registration creates employees; privileged creation requires an administrator. Usernames/emails are normalized and unique. Passwords are stored as Argon2 hashes. Inactive/suspended accounts cannot authenticate.

| Method | Full-name route | Purpose |
| --- | --- | --- |
| POST | /Joseph-Ghanem/users/register | Register a user |
| POST | /Joseph-Ghanem/users/login | Log in with username or email |
| GET | /Joseph-Ghanem/users | List users (administrator or auditor) |
| GET | /Joseph-Ghanem/users/{username} | Retrieve a user by username |
| PUT | /Joseph-Ghanem/users/{user_id} | Update a profile |
| DELETE | /Joseph-Ghanem/users/{user_id} | Delete an unreferenced user |

Detailed parameters, body fields, response fields and actual Postman input/output for each route appear in Section 8. The complete machine-readable schemas are in docs/openapi-users.json.

Execution evidence: 63 Postman cases for Joseph Ghanem across their assigned services. Database records and before/after snapshots are retained under docs/evidence/sprint1.

Example: a successful login returns a time-limited JWT. Protected calls recheck the active account and current role, so suspension and role changes take effect on the next call. The API returns no password hash.

<!-- page -->

## 2. Assets (Joseph Ghanem)

Administrators create/update/delete assets. Analysts see assets related to assigned incidents; auditors read/search. Validate canonical IPv4/IPv6, owner existence, type, criticality and status. Preserve asset-change history after otherwise permitted deletion.

| Method | Full-name route | Purpose |
| --- | --- | --- |
| POST | /Joseph-Ghanem/assets | Create an asset |
| GET | /Joseph-Ghanem/assets | List assets |
| GET | /Joseph-Ghanem/assets/search | Search assets by combined filters |
| GET | /Joseph-Ghanem/assets/{asset_id} | Retrieve an asset |
| PUT | /Joseph-Ghanem/assets/{asset_id} | Update an asset |
| DELETE | /Joseph-Ghanem/assets/{asset_id} | Delete an unreferenced asset |

Detailed parameters, body fields, response fields and actual Postman input/output for each route appear in Section 8. The complete machine-readable schemas are in docs/openapi-assets.json.

Execution evidence: 63 Postman cases for Joseph Ghanem across their assigned services. Database records and before/after snapshots are retained under docs/evidence/sprint1.

<!-- page -->

## 3. Incidents (Joseph Ghanem)

Employees report and view their own incidents; analysts work assigned incidents; administrators assign active analysts. Enforce Open → Under Investigation → Mitigated → Resolved → Closed, preserve notes/resolution dates, and prevent reassignment or notes after closure.

| Method | Full-name route | Purpose |
| --- | --- | --- |
| POST | /Joseph-Ghanem/incidents | Report an incident |
| GET | /Joseph-Ghanem/incidents | List incidents visible to the current user |
| GET | /Joseph-Ghanem/incidents/{incident_id} | Retrieve an incident and investigation notes |
| PUT | /Joseph-Ghanem/incidents/{incident_id}/assign | Assign an active security analyst |
| PUT | /Joseph-Ghanem/incidents/{incident_id}/status | Advance one lifecycle step |
| POST | /Joseph-Ghanem/incidents/{incident_id}/notes | Add an investigation note |

Detailed parameters, body fields, response fields and actual Postman input/output for each route appear in Section 8. The complete machine-readable schemas are in docs/openapi-incidents.json.

Execution evidence: 63 Postman cases for Joseph Ghanem across their assigned services. Database records and before/after snapshots are retained under docs/evidence/sprint1.

Example: an employee submits an incident for a valid asset; the administrator assigns an analyst; that analyst adds a note and advances one lifecycle step at a time. Skipping directly to Closed returns 409 and preserves the stored state.

<!-- page -->

## 4. Threat Intelligence (Tamer Lammam)

Store canonical IP addresses, bare domains, MD5/SHA-1/SHA-256 file hashes and other supported indicators. Reject duplicate type/value pairs. Administrators modify indicators; analysts read/search; auditors list/retrieve according to the selected service matrix.

| Method | Full-name route | Purpose |
| --- | --- | --- |
| POST | /Tamer-Lammam/threats | Create a unique threat indicator |
| GET | /Tamer-Lammam/threats | List threat indicators |
| GET | /Tamer-Lammam/threats/search | Search threats using combined filters |
| GET | /Tamer-Lammam/threats/{threat_id} | Retrieve a threat indicator |
| PUT | /Tamer-Lammam/threats/{threat_id} | Update threat description, severity, or source |
| DELETE | /Tamer-Lammam/threats/{threat_id} | Delete a threat indicator |

Detailed parameters, body fields, response fields and actual Postman input/output for each route appear in Section 8. The complete machine-readable schemas are in docs/openapi-tamer-threats.json.

Execution evidence: 63 Postman cases for Tamer Lammam across their assigned services. Database records and before/after snapshots are retained under docs/evidence/sprint1.

<!-- page -->

## 5. Security Audit Logging (Tamer Lammam)

Persist successful/failed login, account changes, authentication/permission denials and domain modifications. A PostgreSQL trigger prevents log UPDATE. Administrator deletion is explicit. Service deliveries require credentials and idempotency keys; replay receipts survive deletion.

| Method | Full-name route | Purpose |
| --- | --- | --- |
| POST | /Tamer-Lammam/logs | Record an immutable audit event; service delivery requires a retry key |
| GET | /Tamer-Lammam/logs | List security audit records |
| GET | /Tamer-Lammam/logs/search | Search logs by user, UTC date, action, severity, and service |
| GET | /Tamer-Lammam/logs/user/{user_id} | Retrieve one existing user’s audit records |
| GET | /Tamer-Lammam/logs/{log_id} | Retrieve an audit record |
| DELETE | /Tamer-Lammam/logs/{log_id} | Administrator deletion; original receipt is retained |

Detailed parameters, body fields, response fields and actual Postman input/output for each route appear in Section 8. The complete machine-readable schemas are in docs/openapi-tamer-logs.json.

Execution evidence: 63 Postman cases for Tamer Lammam across their assigned services. Database records and before/after snapshots are retained under docs/evidence/sprint1.

<!-- page -->

## 6. Security Reports (Tamer Lammam)

Administrators/auditors request six reports. Aggregate authorized paginated HTTP reads from the owning services, validate source records and timestamps, and return 503 for unavailable/invalid sources. Reports are derived and require no separate table.

| Method | Full-name route | Purpose |
| --- | --- | --- |
| GET | /Tamer-Lammam/reports/summary | Summarize users, assets, incidents, threats, and recent activity |
| GET | /Tamer-Lammam/reports/incidents | Count incidents by severity and status |
| GET | /Tamer-Lammam/reports/assets | Count assets by type and criticality |
| GET | /Tamer-Lammam/reports/threats | Count threats by type and severity; include ten most recent |
| GET | /Tamer-Lammam/reports/vulnerabilities | Count actual vulnerabilities; fail explicitly if source is unavailable |
| GET | /Tamer-Lammam/reports/activity | Summarize actual audit actions and successful/failed login attempts |

Detailed parameters, body fields, response fields and actual Postman input/output for each route appear in Section 8. The complete machine-readable schemas are in docs/openapi-tamer-reports.json.

Execution evidence: 63 Postman cases for Tamer Lammam across their assigned services. Database records and before/after snapshots are retained under docs/evidence/sprint1.

<!-- page -->

## 7. Vulnerabilities (Joe Dib)

Track CVE/CVSS, severity and affected assets. Validate CVSS 0–10 and CVE format. Administrators create/delete; analysts can read/search/update. Enforce Open → Under Investigation → In Progress → Resolved → Closed and record resolution timestamps.

| Method | Full-name route | Purpose |
| --- | --- | --- |
| POST | /Joe-Dib/vulnerabilities | Register an asset vulnerability |
| GET | /Joe-Dib/vulnerabilities | List vulnerabilities with pagination |
| GET | /Joe-Dib/vulnerabilities/search | Search by CVE, severity, asset, and remediation status |
| GET | /Joe-Dib/vulnerabilities/{vulnerability_id} | Retrieve a vulnerability |
| PUT | /Joe-Dib/vulnerabilities/{vulnerability_id} | Update details or advance one remediation step |
| DELETE | /Joe-Dib/vulnerabilities/{vulnerability_id} | Administrator deletion of a vulnerability |

Detailed parameters, body fields, response fields and actual Postman input/output for each route appear in Section 8. The complete machine-readable schemas are in docs/openapi-joe-vulnerabilities.json.

Execution evidence: 61 Postman cases for Joe Dib across their assigned services. Database records and before/after snapshots are retained under docs/evidence/sprint1.

<!-- page -->

## 8. Notifications (Joe Dib)

Store Incident Assignment, Security Alert, System Notification, Threat Alert and Vulnerability Alert. Users read only their own notifications; administrator/auditor access follows the matrix. Repeated mark-read preserves the original read timestamp. Service deliveries are idempotent.

| Method | Full-name route | Purpose |
| --- | --- | --- |
| POST | /Joe-Dib/notifications | Create a user notification; service retries require an idempotency key |
| GET | /Joe-Dib/notifications/search | Search alerts; analysts are restricted to their own |
| GET | /Joe-Dib/notifications/user/{user_id} | List a user’s notifications with ownership checks |
| GET | /Joe-Dib/notifications/{notification_id} | Retrieve a notification visible to the caller |
| DELETE | /Joe-Dib/notifications/{notification_id} | Administrator deletion; delivery receipt is retained |
| PUT | /Joe-Dib/notifications/{notification_id}/read | Mark a notification read; repeat calls preserve the first read time |

Detailed parameters, body fields, response fields and actual Postman input/output for each route appear in Section 8. The complete machine-readable schemas are in docs/openapi-joe-notifications.json.

Execution evidence: 61 Postman cases for Joe Dib across their assigned services. Database records and before/after snapshots are retained under docs/evidence/sprint1.

<!-- page -->

## 9. Playbooks and Response Actions (Joe Dib)

Organize response procedures by category and severity. Maintain unique ordered steps and active analyst assignments. Enforce Pending → In Progress → Completed and completion of earlier steps first. Preserve execution history, calculate progress, and restrict analysts to assigned action updates.

| Method | Full-name route | Purpose |
| --- | --- | --- |
| POST | /Joe-Dib/playbooks | Create an incident response playbook |
| GET | /Joe-Dib/playbooks | List response playbooks |
| GET | /Joe-Dib/playbooks/{playbook_id} | Retrieve ordered actions, execution history, and completion totals |
| DELETE | /Joe-Dib/playbooks/{playbook_id} | Delete a playbook and actions while retaining execution history |
| POST | /Joe-Dib/playbooks/{playbook_id}/actions | Append the next ordered action to a playbook |
| PUT | /Joe-Dib/actions/{action_id}/status | Assign an action or advance Pending → In Progress → Completed |

Detailed parameters, body fields, response fields and actual Postman input/output for each route appear in Section 8. The complete machine-readable schemas are in docs/openapi-joe-playbooks.json.

Execution evidence: 61 Postman cases for Joe Dib across their assigned services. Database records and before/after snapshots are retained under docs/evidence/sprint1.

Example: step 2 cannot start while step 1 is incomplete. Each transition records the actor and previous/current state, then updates completion progress. Invalid ordering returns 409 without changing the response action.

<!-- page -->

# 6. Database Design (Joseph Ghanem; Tamer Lammam; Joe Dib)

Figure 2. Joseph Ghanem; Tamer Lammam; Joe Dib — database relationship design diagram

![Joseph Ghanem; Tamer Lammam; Joe Dib — database relationship design diagram](evidence/sprint1/diagrams/relationships.png)

Core primary keys identify domain records; owner/reporter/assignee/recipient foreign keys link records to users, assets and playbooks. Required relationships use deletion restrictions. Snapshot IDs and delivery receipts deliberately survive the deletion of otherwise removable records.

Timestamps are timezone-aware and returned in UTC. Database constraints enforce uniqueness, enum/state values and step ordering where applicable. API validation adds workflow/ownership checks. Alembic is the canonical migration path; docs/team-database-schema.sql documents the combined table DDL.

<!-- page -->

## Table and field catalog (Joseph Ghanem; Tamer Lammam; Joe Dib)

### audit_receipts

| Field | ORM type | Null? | Key / relationship |
| --- | --- | --- | --- |
| key | VARCHAR(200) | no | PK |
| payload_hash | VARCHAR(64) | no |  |
| log_id | INTEGER | no |  |

### integration_outbox

| Field | ORM type | Null? | Key / relationship |
| --- | --- | --- | --- |
| id | INTEGER | no | PK |
| target | VARCHAR(20) | no |  |
| source_service | VARCHAR(30) | no |  |
| payload | JSON | no |  |
| created_at | DATETIME | no |  |
| delivered_at | DATETIME | yes |  |
| attempts | INTEGER | no |  |
| last_error | VARCHAR(200) | yes |  |

<!-- page -->

## Table and field catalog (Joseph Ghanem; Tamer Lammam; Joe Dib)

### notification_receipts

| Field | ORM type | Null? | Key / relationship |
| --- | --- | --- | --- |
| key | VARCHAR(200) | no | PK |
| payload_hash | VARCHAR(64) | no |  |
| notification_id | INTEGER | no |  |

### threats

| Field | ORM type | Null? | Key / relationship |
| --- | --- | --- | --- |
| id | INTEGER | no | PK |
| threat_type | VARCHAR(30) | no |  |
| threat_value | VARCHAR(512) | no |  |
| description | TEXT | no |  |
| severity | VARCHAR(15) | no |  |
| source | VARCHAR(255) | no |  |
| date_added | DATETIME | no |  |

<!-- page -->

## Table and field catalog (Joseph Ghanem; Tamer Lammam; Joe Dib)

### users

| Field | ORM type | Null? | Key / relationship |
| --- | --- | --- | --- |
| id | INTEGER | no | PK |
| full_name | VARCHAR(150) | no |  |
| username | VARCHAR(50) | no |  |
| email | VARCHAR(254) | no |  |
| password_hash | VARCHAR(255) | no |  |
| department | VARCHAR(100) | no |  |
| role | VARCHAR(30) | no |  |
| account_status | VARCHAR(20) | no |  |
| created_at | DATETIME | no |  |
| last_login_at | DATETIME | yes |  |

### action_history

| Field | ORM type | Null? | Key / relationship |
| --- | --- | --- | --- |
| id | INTEGER | no | PK |
| action_id | INTEGER | no |  |
| playbook_id | INTEGER | no |  |
| actor_id | INTEGER | yes | FK → users.id |
| previous_status | VARCHAR(15) | yes |  |
| status | VARCHAR(15) | no |  |
| assigned_user_id | INTEGER | yes |  |
| description | TEXT | no |  |
| step_number | INTEGER | no |  |
| changed_at | DATETIME | no |  |

<!-- page -->

## Table and field catalog (Joseph Ghanem; Tamer Lammam; Joe Dib)

### asset_history

| Field | ORM type | Null? | Key / relationship |
| --- | --- | --- | --- |
| id | INTEGER | no | PK |
| asset_id | INTEGER | no |  |
| actor_id | INTEGER | yes | FK → users.id |
| action | VARCHAR(20) | no |  |
| snapshot | JSON | no |  |
| created_at | DATETIME | no |  |

### assets

| Field | ORM type | Null? | Key / relationship |
| --- | --- | --- | --- |
| id | INTEGER | no | PK |
| name | VARCHAR(150) | no |  |
| asset_type | VARCHAR(30) | no |  |
| ip_address | VARCHAR(45) | no |  |
| operating_system | VARCHAR(100) | yes |  |
| department | VARCHAR(100) | no |  |
| owner_id | INTEGER | no | FK → users.id |
| location | VARCHAR(200) | yes |  |
| criticality | VARCHAR(15) | no |  |
| status | VARCHAR(25) | no |  |

<!-- page -->

## Table and field catalog (Joseph Ghanem; Tamer Lammam; Joe Dib)

### logs

| Field | ORM type | Null? | Key / relationship |
| --- | --- | --- | --- |
| id | INTEGER | no | PK |
| user_id | INTEGER | yes | FK → users.id |
| original_user_id | INTEGER | yes |  |
| action | VARCHAR(100) | no |  |
| description | TEXT | no |  |
| timestamp | DATETIME | no |  |
| severity | VARCHAR(15) | no |  |
| related_service | VARCHAR(60) | no |  |

### notifications

| Field | ORM type | Null? | Key / relationship |
| --- | --- | --- | --- |
| id | INTEGER | no | PK |
| user_id | INTEGER | no | FK → users.id |
| title | VARCHAR(200) | no |  |
| message | TEXT | no |  |
| notification_type | VARCHAR(30) | no |  |
| severity | VARCHAR(15) | no |  |
| status | VARCHAR(10) | no |  |
| created_at | DATETIME | no |  |
| read_at | DATETIME | yes |  |

<!-- page -->

## Table and field catalog (Joseph Ghanem; Tamer Lammam; Joe Dib)

### playbooks

| Field | ORM type | Null? | Key / relationship |
| --- | --- | --- | --- |
| id | INTEGER | no | PK |
| name | VARCHAR(200) | no |  |
| description | TEXT | no |  |
| incident_category | VARCHAR(100) | no |  |
| severity | VARCHAR(15) | no |  |
| created_by | INTEGER | no | FK → users.id |
| created_at | DATETIME | no |  |

### incidents

| Field | ORM type | Null? | Key / relationship |
| --- | --- | --- | --- |
| id | INTEGER | no | PK |
| title | VARCHAR(200) | no |  |
| description | TEXT | no |  |
| category | VARCHAR(100) | no |  |
| severity | VARCHAR(15) | no |  |
| reporter_id | INTEGER | no | FK → users.id |
| asset_id | INTEGER | no | FK → assets.id |
| assigned_analyst_id | INTEGER | yes | FK → users.id |
| status | VARCHAR(25) | no |  |
| created_at | DATETIME | no |  |
| resolved_at | DATETIME | yes |  |

<!-- page -->

## Table and field catalog (Joseph Ghanem; Tamer Lammam; Joe Dib)

### response_actions

| Field | ORM type | Null? | Key / relationship |
| --- | --- | --- | --- |
| id | INTEGER | no | PK |
| playbook_id | INTEGER | no | FK → playbooks.id |
| description | TEXT | no |  |
| step_number | INTEGER | no |  |
| status | VARCHAR(15) | no |  |
| assigned_user_id | INTEGER | yes | FK → users.id |
| completed_at | DATETIME | yes |  |

### vulnerabilities

| Field | ORM type | Null? | Key / relationship |
| --- | --- | --- | --- |
| id | INTEGER | no | PK |
| title | VARCHAR(200) | no |  |
| description | TEXT | no |  |
| cve_identifier | VARCHAR(40) | no |  |
| cvss_score | NUMERIC(3, 1) | no |  |
| severity | VARCHAR(15) | no |  |
| asset_id | INTEGER | no | FK → assets.id |
| discovery_source | VARCHAR(255) | no |  |
| status | VARCHAR(25) | no |  |
| created_at | DATETIME | no |  |
| resolved_at | DATETIME | yes |  |

<!-- page -->

## Table and field catalog (Joseph Ghanem; Tamer Lammam; Joe Dib)

### investigation_notes

| Field | ORM type | Null? | Key / relationship |
| --- | --- | --- | --- |
| id | INTEGER | no | PK |
| incident_id | INTEGER | no | FK → incidents.id |
| analyst_id | INTEGER | no | FK → users.id |
| content | TEXT | no |  |
| created_at | DATETIME | no |  |

<!-- page -->

## Stored record evidence (Joseph Ghanem; Tamer Lammam; Joe Dib)

These figures are labeled SQL-result viewers of actual SELECT output from the isolated project database. They are not screenshots of pgAdmin or Postman. Raw queries, rows and capture timestamps are preserved in database-snapshots.json. Password hashes are excluded from record exports.

Figure 3. Joseph Ghanem; Tamer Lammam; Joe Dib — actual database column structure, sample of complete SQL export

![Joseph Ghanem; Tamer Lammam; Joe Dib — actual database column structure, sample of complete SQL export](evidence/sprint1/database/schema.png)

Figure 4. Joseph Ghanem; Tamer Lammam; Joe Dib — actual primary/foreign/unique keys, sample of complete SQL export

![Joseph Ghanem; Tamer Lammam; Joe Dib — actual primary/foreign/unique keys, sample of complete SQL export](evidence/sprint1/database/keys.png)

<!-- page -->

### Stored users (Joseph Ghanem; Tamer Lammam; Joe Dib)

Figure 5. Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL users records

![Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL users records](evidence/sprint1/database/users.png)

<!-- page -->

### Stored assets (Joseph Ghanem; Tamer Lammam; Joe Dib)

Figure 6. Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL assets records

![Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL assets records](evidence/sprint1/database/assets.png)

<!-- page -->

### Stored incidents (Joseph Ghanem; Tamer Lammam; Joe Dib)

Figure 7. Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL incidents records

![Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL incidents records](evidence/sprint1/database/incidents.png)

<!-- page -->

### Stored investigation_notes (Joseph Ghanem; Tamer Lammam; Joe Dib)

Figure 8. Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL investigation_notes records

![Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL investigation_notes records](evidence/sprint1/database/investigation_notes.png)

<!-- page -->

### Stored threats (Joseph Ghanem; Tamer Lammam; Joe Dib)

Figure 9. Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL threats records

![Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL threats records](evidence/sprint1/database/threats.png)

<!-- page -->

### Stored logs (Joseph Ghanem; Tamer Lammam; Joe Dib)

Figure 10. Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL logs records

![Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL logs records](evidence/sprint1/database/logs.png)

<!-- page -->

### Stored vulnerabilities (Joseph Ghanem; Tamer Lammam; Joe Dib)

Figure 11. Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL vulnerabilities records

![Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL vulnerabilities records](evidence/sprint1/database/vulnerabilities.png)

<!-- page -->

### Stored notifications (Joseph Ghanem; Tamer Lammam; Joe Dib)

Figure 12. Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL notifications records

![Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL notifications records](evidence/sprint1/database/notifications.png)

<!-- page -->

### Stored playbooks (Joseph Ghanem; Tamer Lammam; Joe Dib)

Figure 13. Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL playbooks records

![Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL playbooks records](evidence/sprint1/database/playbooks.png)

<!-- page -->

### Stored response_actions (Joseph Ghanem; Tamer Lammam; Joe Dib)

Figure 14. Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL response_actions records

![Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL response_actions records](evidence/sprint1/database/response_actions.png)

<!-- page -->

### Stored action_history (Joseph Ghanem; Tamer Lammam; Joe Dib)

Figure 15. Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL action_history records

![Joseph Ghanem; Tamer Lammam; Joe Dib — actual PostgreSQL action_history records](evidence/sprint1/database/action_history.png)

<!-- page -->

## Before / after persistence (Joseph Ghanem; Tamer Lammam; Joe Dib)

Actual SELECT snapshots are captured immediately before and after every successful domain mutation in the Postman run. For rejected operations the persisted state is preserved. The paired figures below show selected changes; the complete timestamped snapshots remain in the shared JSON export.

Figure 16. Joseph Ghanem; Tamer Lammam; Joe Dib — real before/after profile records

![Joseph Ghanem; Tamer Lammam; Joe Dib — real before/after profile records](evidence/sprint1/database/before-after-profile.png)

<!-- page -->

Figure 17. Joseph Ghanem; Tamer Lammam; Joe Dib — real before/after asset records

![Joseph Ghanem; Tamer Lammam; Joe Dib — real before/after asset records](evidence/sprint1/database/before-after-asset.png)

<!-- page -->

Figure 18. Joseph Ghanem; Tamer Lammam; Joe Dib — real before/after incident records

![Joseph Ghanem; Tamer Lammam; Joe Dib — real before/after incident records](evidence/sprint1/database/before-after-incident.png)

<!-- page -->

Figure 19. Joseph Ghanem; Tamer Lammam; Joe Dib — real before/after threat records

![Joseph Ghanem; Tamer Lammam; Joe Dib — real before/after threat records](evidence/sprint1/database/before-after-threat.png)

<!-- page -->

Figure 20. Joseph Ghanem; Tamer Lammam; Joe Dib — real before/after notification records

![Joseph Ghanem; Tamer Lammam; Joe Dib — real before/after notification records](evidence/sprint1/database/before-after-notification.png)

<!-- page -->

Figure 21. Joseph Ghanem; Tamer Lammam; Joe Dib — real before/after action records

![Joseph Ghanem; Tamer Lammam; Joe Dib — real before/after action records](evidence/sprint1/database/before-after-action.png)

<!-- page -->

# 7. Error Handling and Validation (Joseph Ghanem; Tamer Lammam; Joe Dib)

All services return a consistent error object: status="error", message, and field/message validation details when relevant. Pydantic validation rejects invalid fields, enum values, empty values and malformed input. ORM queries bind parameters; submitted data is not concatenated into SQL.

| HTTP | Meaning |
| --- | --- |
| 401 | Missing/invalid authentication or inactive account |
| 403 | Role or object-ownership denial |
| 404 | Unknown record |
| 409 | Duplicate, referenced record, or invalid lifecycle/order |
| 422 | Invalid request format/value |
| 503 | Unavailable database, identity, report source, or security logging |

The shared authentication handler records credential-free denial events for all nine services. Failed login has one specific login_failed event. If authentication-denial logging is unavailable, the operation fails closed with 503. Role/ownership denials retain permission_denied events.

<!-- page -->

Joseph Ghanem — Reject invalid IP | POST http://127.0.0.1:55666/Joseph-Ghanem/assets | HTTP 422

Figure 22. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/027-joseph-ghanem-reject-invalid-ip-request.png)

Figure 23. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/027-joseph-ghanem-reject-invalid-ip-response.png)

<!-- page -->

Joseph Ghanem — Reject skipped lifecycle step | PUT http://127.0.0.1:55667/Joseph-Ghanem/incidents/1/status | HTTP 409

Figure 24. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/054-joseph-ghanem-reject-skipped-lifecycle-step-request.png)

Figure 25. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/054-joseph-ghanem-reject-skipped-lifecycle-step-response.png)

<!-- page -->

Tamer Lammam — Reject invalid log severity | POST http://127.0.0.1:55669/Tamer-Lammam/logs | HTTP 422

Figure 26. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/101-tamer-lammam-reject-invalid-log-severity-request.png)

Figure 27. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/101-tamer-lammam-reject-invalid-log-severity-response.png)

<!-- page -->

Joe Dib — Reject CVSS outside range | POST http://127.0.0.1:55671/Joe-Dib/vulnerabilities | HTTP 422

Figure 28. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/143-joe-dib-reject-cvss-outside-range-request.png)

Figure 29. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/143-joe-dib-reject-cvss-outside-range-response.png)

<!-- page -->

Joe Dib — Reject out-of-order execution | PUT http://127.0.0.1:55673/Joe-Dib/actions/2/status | HTTP 409

Figure 30. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/177-joe-dib-reject-out-of-order-execution-request.png)

Figure 31. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/177-joe-dib-reject-out-of-order-execution-response.png)

<!-- page -->

# 8. API Documentation (Joseph Ghanem; Tamer Lammam; Joe Dib)

The following 54 route records document every required API. Each includes purpose, method, full-name route, parameters, body fields, response shape, error codes and genuine Postman request/response figures. Optional operational/administration routes are also documented in the OpenAPI exports and member API references.

Postman collections: postman/Joseph-Ghanem.postman_collection.json (63 requests), postman/Tamer-Lammam.postman_collection.json (63), postman/Joe-Dib.postman_collection.json (61). All requests have descriptions. Run in order with a private environment generated from local demo accounts; never commit generated credentials.

| Verification | Observed result |
| --- | --- |
| PostgreSQL tests | 147 tests and 10 subtests passed under UTC and Asia/Beirut |
| Live nine-service checks | 68 passed; includes audit denials, retries/recovery, lifecycle and database report reconciliation |
| Postman desktop | 187 actual UI executions captured |
| Newman | 187 requests; 189 assertions; zero failures |

Long JSON lists are shown as the visible response viewport in the figures; full field definitions are in the referenced OpenAPI schemas. Token-bearing login bodies and password-bearing request bodies are excluded from shared images. The stored credentials were generated for this disposable evidence session.

<!-- page -->

## Users and Identity — Register a user (Joseph Ghanem)

POST /Joseph-Ghanem/users/register

Parameters: none.

JSON body: full_name [required], username [required], email [required], password [required], department [required], role [optional].

Success: HTTP 201; UserView. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — Register public employee | POST http://127.0.0.1:55665/Joseph-Ghanem/users/register | HTTP 201

Figure 32. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/001-joseph-ghanem-register-public-employee-request.png)

Figure 33. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/001-joseph-ghanem-register-public-employee-response.png)

Credential-bearing request/response bodies are excluded from shared figures. The URL, method and actual status remain captured. Subsequent protected requests verify authenticated access.

<!-- page -->

## Users and Identity — Log in with username or email (Joseph Ghanem)

POST /Joseph-Ghanem/users/login

Parameters: none.

JSON body: identifier [required], password [required].

Success: HTTP 200; TokenView. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — Login admin | POST http://127.0.0.1:55665/Joseph-Ghanem/users/login | HTTP 200

Figure 34. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/005-joseph-ghanem-login-admin-request.png)

Figure 35. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/005-joseph-ghanem-login-admin-response.png)

Credential-bearing request/response bodies are excluded from shared figures. The URL, method and actual status remain captured. Subsequent protected requests verify authenticated access.

<!-- page -->

## Users and Identity — List users (administrator or auditor) (Joseph Ghanem)

GET /Joseph-Ghanem/users

Parameters: limit (query, optional); offset (query, optional).

Request body: none.

Success: HTTP 200; array of UserView. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — List users as admin | GET http://127.0.0.1:55665/Joseph-Ghanem/users | HTTP 200

Figure 36. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/011-joseph-ghanem-list-users-as-admin-request.png)

Figure 37. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/011-joseph-ghanem-list-users-as-admin-response.png)

<!-- page -->

## Users and Identity — Retrieve a user by username (Joseph Ghanem)

GET /Joseph-Ghanem/users/{username}

Parameters: username (path, required).

Request body: none.

Success: HTTP 200; UserView. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — Get own user profile | GET http://127.0.0.1:55665/Joseph-Ghanem/users/evidence_employee | HTTP 200

Figure 38. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/013-joseph-ghanem-get-own-user-profile-request.png)

Figure 39. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/013-joseph-ghanem-get-own-user-profile-response.png)

<!-- page -->

## Users and Identity — Update a profile (Joseph Ghanem)

PUT /Joseph-Ghanem/users/{user_id}

Parameters: user_id (path, required).

JSON body: full_name [optional], email [optional], department [optional].

Success: HTTP 200; UserView. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — Update own profile | PUT http://127.0.0.1:55665/Joseph-Ghanem/users/3 | HTTP 200

Figure 40. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/016-joseph-ghanem-update-own-profile-request.png)

Figure 41. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/016-joseph-ghanem-update-own-profile-response.png)

<!-- page -->

## Users and Identity — Delete an unreferenced user (Joseph Ghanem)

DELETE /Joseph-Ghanem/users/{user_id}

Parameters: user_id (path, required).

Request body: none.

Success: HTTP 204; no body. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — Delete managed demo user | DELETE http://127.0.0.1:55665/Joseph-Ghanem/users/7 | HTTP 204

Figure 42. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/025-joseph-ghanem-delete-managed-demo-user-request.png)

Figure 43. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/025-joseph-ghanem-delete-managed-demo-user-response.png)

<!-- page -->

## Assets — Create an asset (Joseph Ghanem)

POST /Joseph-Ghanem/assets

Parameters: none.

JSON body: name [required], asset_type [required], ip_address [required], operating_system [optional], department [required], owner_id [required], location [optional], criticality [required], status [optional].

Success: HTTP 201; AssetView. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — Create asset | POST http://127.0.0.1:55666/Joseph-Ghanem/assets | HTTP 201

Figure 44. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/028-joseph-ghanem-create-asset-request.png)

Figure 45. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/028-joseph-ghanem-create-asset-response.png)

<!-- page -->

## Assets — List assets (Joseph Ghanem)

GET /Joseph-Ghanem/assets

Parameters: limit (query, optional); offset (query, optional).

Request body: none.

Success: HTTP 200; array of AssetView. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — List assets | GET http://127.0.0.1:55666/Joseph-Ghanem/assets | HTTP 200

Figure 46. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/029-joseph-ghanem-list-assets-request.png)

Figure 47. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/029-joseph-ghanem-list-assets-response.png)

<!-- page -->

## Assets — Search assets by combined filters (Joseph Ghanem)

GET /Joseph-Ghanem/assets/search

Parameters: name (query, optional); asset_type (query, optional); ip_address (query, optional); department (query, optional); criticality (query, optional); limit (query, optional); offset (query, optional).

Request body: none.

Success: HTTP 200; array of AssetView. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — Search assets by name | GET http://127.0.0.1:55666/Joseph-Ghanem/assets/search?name=Postman | HTTP 200

Figure 48. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/033-joseph-ghanem-search-assets-by-name-request.png)

Figure 49. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/033-joseph-ghanem-search-assets-by-name-response.png)

<!-- page -->

## Assets — Retrieve an asset (Joseph Ghanem)

GET /Joseph-Ghanem/assets/{asset_id}

Parameters: asset_id (path, required).

Request body: none.

Success: HTTP 200; AssetView. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — Get specific asset | GET http://127.0.0.1:55666/Joseph-Ghanem/assets/1 | HTTP 200

Figure 50. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/030-joseph-ghanem-get-specific-asset-request.png)

Figure 51. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/030-joseph-ghanem-get-specific-asset-response.png)

<!-- page -->

## Assets — Update an asset (Joseph Ghanem)

PUT /Joseph-Ghanem/assets/{asset_id}

Parameters: asset_id (path, required).

JSON body: name [optional], owner_id [optional], department [optional], criticality [optional], status [optional], location [optional], operating_system [optional].

Success: HTTP 200; AssetView. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — Update asset status | PUT http://127.0.0.1:55666/Joseph-Ghanem/assets/1 | HTTP 200

Figure 52. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/038-joseph-ghanem-update-asset-status-request.png)

Figure 53. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/038-joseph-ghanem-update-asset-status-response.png)

<!-- page -->

## Assets — Delete an unreferenced asset (Joseph Ghanem)

DELETE /Joseph-Ghanem/assets/{asset_id}

Parameters: asset_id (path, required).

Request body: none.

Success: HTTP 204; no body. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — Delete unreferenced asset | DELETE http://127.0.0.1:55666/Joseph-Ghanem/assets/2 | HTTP 204

Figure 54. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/041-joseph-ghanem-delete-unreferenced-asset-request.png)

Figure 55. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/041-joseph-ghanem-delete-unreferenced-asset-response.png)

<!-- page -->

## Incidents — Report an incident (Joseph Ghanem)

POST /Joseph-Ghanem/incidents

Parameters: none.

JSON body: title [required], description [required], category [required], severity [required], reporter_id [required], asset_id [required].

Success: HTTP 201; IncidentView. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — Create incident as reporter | POST http://127.0.0.1:55667/Joseph-Ghanem/incidents | HTTP 201

Figure 56. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/043-joseph-ghanem-create-incident-as-reporter-request.png)

Figure 57. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/043-joseph-ghanem-create-incident-as-reporter-response.png)

<!-- page -->

## Incidents — List incidents visible to the current user (Joseph Ghanem)

GET /Joseph-Ghanem/incidents

Parameters: limit (query, optional); offset (query, optional).

Request body: none.

Success: HTTP 200; array of IncidentView. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — List submitted incidents | GET http://127.0.0.1:55667/Joseph-Ghanem/incidents | HTTP 200

Figure 58. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/045-joseph-ghanem-list-submitted-incidents-request.png)

Figure 59. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/045-joseph-ghanem-list-submitted-incidents-response.png)

<!-- page -->

## Incidents — Retrieve an incident and investigation notes (Joseph Ghanem)

GET /Joseph-Ghanem/incidents/{incident_id}

Parameters: incident_id (path, required).

Request body: none.

Success: HTTP 200; IncidentDetail. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — Get incident | GET http://127.0.0.1:55667/Joseph-Ghanem/incidents/1 | HTTP 200

Figure 60. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/047-joseph-ghanem-get-incident-request.png)

Figure 61. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/047-joseph-ghanem-get-incident-response.png)

<!-- page -->

## Incidents — Assign an active security analyst (Joseph Ghanem)

PUT /Joseph-Ghanem/incidents/{incident_id}/assign

Parameters: incident_id (path, required).

JSON body: analyst_id [required].

Success: HTTP 200; IncidentView. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — Assign incident | PUT http://127.0.0.1:55667/Joseph-Ghanem/incidents/1/assign | HTTP 200

Figure 62. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/051-joseph-ghanem-assign-incident-request.png)

Figure 63. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/051-joseph-ghanem-assign-incident-response.png)

<!-- page -->

## Incidents — Advance one lifecycle step (Joseph Ghanem)

PUT /Joseph-Ghanem/incidents/{incident_id}/status

Parameters: incident_id (path, required).

JSON body: status [required].

Success: HTTP 200; IncidentView. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — Advance to Under Investigation | PUT http://127.0.0.1:55667/Joseph-Ghanem/incidents/1/status | HTTP 200

Figure 64. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/057-joseph-ghanem-advance-to-under-investigation-request.png)

Figure 65. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/057-joseph-ghanem-advance-to-under-investigation-response.png)

<!-- page -->

## Incidents — Add an investigation note (Joseph Ghanem)

POST /Joseph-Ghanem/incidents/{incident_id}/notes

Parameters: incident_id (path, required).

JSON body: content [required].

Success: HTTP 201; NoteView. Errors: 422, 401, 403, 404, 409, 503.

Joseph Ghanem — Add investigation note | POST http://127.0.0.1:55667/Joseph-Ghanem/incidents/1/notes | HTTP 201

Figure 66. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/056-joseph-ghanem-add-investigation-note-request.png)

Figure 67. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/056-joseph-ghanem-add-investigation-note-response.png)

<!-- page -->

## Threat Intelligence — Create a unique threat indicator (Tamer Lammam)

POST /Tamer-Lammam/threats

Parameters: none.

JSON body: threat_type [required], threat_value [required], description [required], severity [required], source [required].

Success: HTTP 201; ThreatView. Errors: 422, 401, 403, 404, 409, 503.

Tamer Lammam — Create domain threat | POST http://127.0.0.1:55668/Tamer-Lammam/threats | HTTP 201

Figure 68. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/074-tamer-lammam-create-domain-threat-request.png)

Figure 69. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/074-tamer-lammam-create-domain-threat-response.png)

<!-- page -->

## Threat Intelligence — List threat indicators (Tamer Lammam)

GET /Tamer-Lammam/threats

Parameters: limit (query, optional); offset (query, optional).

Request body: none.

Success: HTTP 200; array of ThreatView. Errors: 422, 401, 403, 404, 409, 503.

Tamer Lammam — List threats | GET http://127.0.0.1:55668/Tamer-Lammam/threats?limit=200 | HTTP 200

Figure 70. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/085-tamer-lammam-list-threats-request.png)

Figure 71. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/085-tamer-lammam-list-threats-response.png)

<!-- page -->

## Threat Intelligence — Search threats using combined filters (Tamer Lammam)

GET /Tamer-Lammam/threats/search

Parameters: threat_type (query, optional); threat_value (query, optional); severity (query, optional); source (query, optional); limit (query, optional); offset (query, optional).

Request body: none.

Success: HTTP 200; array of ThreatView. Errors: 422, 401, 403, 404, 409, 503.

Tamer Lammam — Search threats by type value severity source | GET http://127.0.0.1:55668/Tamer-Lammam/threats/search?threat_type=Domain&threat_value=1792485338708.example&severity=Critical&source=Tamer | HTTP 200

Figure 72. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/090-tamer-lammam-search-threats-by-type-value-severity-source-request.png)

Figure 73. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/090-tamer-lammam-search-threats-by-type-value-severity-source-response.png)

<!-- page -->

## Threat Intelligence — Retrieve a threat indicator (Tamer Lammam)

GET /Tamer-Lammam/threats/{threat_id}

Parameters: threat_id (path, required).

Request body: none.

Success: HTTP 200; ThreatView. Errors: 422, 401, 403, 404, 409, 503.

Tamer Lammam — Retrieve threat | GET http://127.0.0.1:55668/Tamer-Lammam/threats/1 | HTTP 200

Figure 74. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/088-tamer-lammam-retrieve-threat-request.png)

Figure 75. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/088-tamer-lammam-retrieve-threat-response.png)

<!-- page -->

## Threat Intelligence — Update threat description, severity, or source (Tamer Lammam)

PUT /Tamer-Lammam/threats/{threat_id}

Parameters: threat_id (path, required).

JSON body: description [optional], severity [optional], source [optional].

Success: HTTP 200; ThreatView. Errors: 422, 401, 403, 404, 409, 503.

Tamer Lammam — Update threat | PUT http://127.0.0.1:55668/Tamer-Lammam/threats/1 | HTTP 200

Figure 76. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/092-tamer-lammam-update-threat-request.png)

Figure 77. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/092-tamer-lammam-update-threat-response.png)

<!-- page -->

## Threat Intelligence — Delete a threat indicator (Tamer Lammam)

DELETE /Tamer-Lammam/threats/{threat_id}

Parameters: threat_id (path, required).

Request body: none.

Success: HTTP 204; no body. Errors: 422, 401, 403, 404, 409, 503.

Tamer Lammam — Delete threat | DELETE http://127.0.0.1:55668/Tamer-Lammam/threats/5 | HTTP 204

Figure 78. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/097-tamer-lammam-delete-threat-request.png)

Figure 79. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/097-tamer-lammam-delete-threat-response.png)

<!-- page -->

## Security Audit Logging — Record an immutable audit event; service delivery requires a retry key (Tamer Lammam)

POST /Tamer-Lammam/logs

Parameters: idempotency-key (header, optional).

JSON body: user_id [required], action [required], description [required], severity [required], related_service [required], timestamp [optional].

Success: HTTP 201; JSON record/report. Errors: 422, 401, 403, 404, 409, 503.

Tamer Lammam — Create administrator log | POST http://127.0.0.1:55669/Tamer-Lammam/logs | HTTP 201

Figure 80. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/099-tamer-lammam-create-administrator-log-request.png)

Figure 81. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/099-tamer-lammam-create-administrator-log-response.png)

<!-- page -->

## Security Audit Logging — List security audit records (Tamer Lammam)

GET /Tamer-Lammam/logs

Parameters: limit (query, optional); offset (query, optional).

Request body: none.

Success: HTTP 200; array of LogView. Errors: 422, 401, 403, 404, 409, 503.

Tamer Lammam — List logs | GET http://127.0.0.1:55669/Tamer-Lammam/logs?limit=200 | HTTP 200

Figure 82. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/102-tamer-lammam-list-logs-request.png)

Figure 83. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/102-tamer-lammam-list-logs-response.png)

<!-- page -->

## Security Audit Logging — Search logs by user, UTC date, action, severity, and service (Tamer Lammam)

GET /Tamer-Lammam/logs/search

Parameters: user_id (query, optional); date (query, optional); action (query, optional); severity (query, optional); related_service (query, optional); limit (query, optional); offset (query, optional).

Request body: none.

Success: HTTP 200; array of LogView. Errors: 422, 401, 403, 404, 409, 503.

Tamer Lammam — Search logs by combined filters | GET http://127.0.0.1:55669/Tamer-Lammam/logs/search?user_id=3&action=manual_review&severity=Information&related_service=tamer_verification | HTTP 200

Figure 84. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/106-tamer-lammam-search-logs-by-combined-filters-request.png)

Figure 85. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/106-tamer-lammam-search-logs-by-combined-filters-response.png)

<!-- page -->

## Security Audit Logging — Retrieve one existing user’s audit records (Tamer Lammam)

GET /Tamer-Lammam/logs/user/{user_id}

Parameters: user_id (path, required); limit (query, optional); offset (query, optional).

Request body: none.

Success: HTTP 200; array of LogView. Errors: 422, 401, 403, 404, 409, 503.

Tamer Lammam — Retrieve logs by user | GET http://127.0.0.1:55669/Tamer-Lammam/logs/user/3 | HTTP 200

Figure 86. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/109-tamer-lammam-retrieve-logs-by-user-request.png)

Figure 87. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/109-tamer-lammam-retrieve-logs-by-user-response.png)

<!-- page -->

## Security Audit Logging — Retrieve an audit record (Tamer Lammam)

GET /Tamer-Lammam/logs/{log_id}

Parameters: log_id (path, required).

Request body: none.

Success: HTTP 200; LogView. Errors: 422, 401, 403, 404, 409, 503.

Tamer Lammam — Retrieve log | GET http://127.0.0.1:55669/Tamer-Lammam/logs/75 | HTTP 200

Figure 88. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/104-tamer-lammam-retrieve-log-request.png)

Figure 89. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/104-tamer-lammam-retrieve-log-response.png)

<!-- page -->

## Security Audit Logging — Administrator deletion; original receipt is retained (Tamer Lammam)

DELETE /Tamer-Lammam/logs/{log_id}

Parameters: log_id (path, required).

Request body: none.

Success: HTTP 204; no body. Errors: 422, 401, 403, 404, 409, 503.

Tamer Lammam — Delete log as administrator | DELETE http://127.0.0.1:55669/Tamer-Lammam/logs/75 | HTTP 204

Figure 90. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/115-tamer-lammam-delete-log-as-administrator-request.png)

Figure 91. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/115-tamer-lammam-delete-log-as-administrator-response.png)

<!-- page -->

## Security Reports — Summarize users, assets, incidents, threats, and recent activity (Tamer Lammam)

GET /Tamer-Lammam/reports/summary

Parameters: none.

Request body: none.

Success: HTTP 200; Summary. Errors: 401, 403, 404, 409, 422, 503.

Tamer Lammam — Generate summary report | GET http://127.0.0.1:55670/Tamer-Lammam/reports/summary | HTTP 200

Figure 92. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/119-tamer-lammam-generate-summary-report-request.png)

Figure 93. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/119-tamer-lammam-generate-summary-report-response.png)

<!-- page -->

## Security Reports — Count incidents by severity and status (Tamer Lammam)

GET /Tamer-Lammam/reports/incidents

Parameters: none.

Request body: none.

Success: HTTP 200; IncidentReport. Errors: 401, 403, 404, 409, 422, 503.

Tamer Lammam — Generate incidents report | GET http://127.0.0.1:55670/Tamer-Lammam/reports/incidents | HTTP 200

Figure 94. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/120-tamer-lammam-generate-incidents-report-request.png)

Figure 95. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/120-tamer-lammam-generate-incidents-report-response.png)

<!-- page -->

## Security Reports — Count assets by type and criticality (Tamer Lammam)

GET /Tamer-Lammam/reports/assets

Parameters: none.

Request body: none.

Success: HTTP 200; AssetReport. Errors: 401, 403, 404, 409, 422, 503.

Tamer Lammam — Generate assets report | GET http://127.0.0.1:55670/Tamer-Lammam/reports/assets | HTTP 200

Figure 96. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/121-tamer-lammam-generate-assets-report-request.png)

Figure 97. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/121-tamer-lammam-generate-assets-report-response.png)

<!-- page -->

## Security Reports — Count threats by type and severity; include ten most recent (Tamer Lammam)

GET /Tamer-Lammam/reports/threats

Parameters: none.

Request body: none.

Success: HTTP 200; ThreatReport. Errors: 401, 403, 404, 409, 422, 503.

Tamer Lammam — Generate threats report | GET http://127.0.0.1:55670/Tamer-Lammam/reports/threats | HTTP 200

Figure 98. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/122-tamer-lammam-generate-threats-report-request.png)

Figure 99. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/122-tamer-lammam-generate-threats-report-response.png)

<!-- page -->

## Security Reports — Count actual vulnerabilities; fail explicitly if source is unavailable (Tamer Lammam)

GET /Tamer-Lammam/reports/vulnerabilities

Parameters: none.

Request body: none.

Success: HTTP 200; VulnerabilityReport. Errors: 401, 403, 404, 409, 422, 503.

Tamer Lammam — Generate vulnerabilities report from Joe API | GET http://127.0.0.1:55670/Tamer-Lammam/reports/vulnerabilities | HTTP 200

Figure 100. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/124-tamer-lammam-generate-vulnerabilities-report-from-joe-api-request.png)

Figure 101. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/124-tamer-lammam-generate-vulnerabilities-report-from-joe-api-response.png)

<!-- page -->

## Security Reports — Summarize actual audit actions and successful/failed login attempts (Tamer Lammam)

GET /Tamer-Lammam/reports/activity

Parameters: none.

Request body: none.

Success: HTTP 200; ActivityReport. Errors: 401, 403, 404, 409, 422, 503.

Tamer Lammam — Generate activity report | GET http://127.0.0.1:55670/Tamer-Lammam/reports/activity | HTTP 200

Figure 102. Tamer Lammam — actual Postman request

![Tamer Lammam — actual Postman request](evidence/sprint1/postman/123-tamer-lammam-generate-activity-report-request.png)

Figure 103. Tamer Lammam — actual Postman response

![Tamer Lammam — actual Postman response](evidence/sprint1/postman/123-tamer-lammam-generate-activity-report-response.png)

<!-- page -->

## Vulnerabilities — Register an asset vulnerability (Joe Dib)

POST /Joe-Dib/vulnerabilities

Parameters: none.

JSON body: title [required], description [required], cve_identifier [required], cvss_score [required], severity [required], asset_id [required], discovery_source [required].

Success: HTTP 201; VulnerabilityView. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Create vulnerability | POST http://127.0.0.1:55671/Joe-Dib/vulnerabilities | HTTP 201

Figure 104. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/133-joe-dib-create-vulnerability-request.png)

Figure 105. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/133-joe-dib-create-vulnerability-response.png)

<!-- page -->

## Vulnerabilities — List vulnerabilities with pagination (Joe Dib)

GET /Joe-Dib/vulnerabilities

Parameters: limit (query, optional); offset (query, optional).

Request body: none.

Success: HTTP 200; array of VulnerabilityView. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — List vulnerabilities | GET http://127.0.0.1:55671/Joe-Dib/vulnerabilities?limit=2 | HTTP 200

Figure 106. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/135-joe-dib-list-vulnerabilities-request.png)

Figure 107. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/135-joe-dib-list-vulnerabilities-response.png)

<!-- page -->

## Vulnerabilities — Search by CVE, severity, asset, and remediation status (Joe Dib)

GET /Joe-Dib/vulnerabilities/search

Parameters: cve_identifier (query, optional); severity (query, optional); asset_id (query, optional); status (query, optional); limit (query, optional); offset (query, optional).

Request body: none.

Success: HTTP 200; array of VulnerabilityView. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Search by CVE | GET http://127.0.0.1:55671/Joe-Dib/vulnerabilities/search?cve_identifier=CVE-2026-10001 | HTTP 200

Figure 108. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/137-joe-dib-search-by-cve-request.png)

Figure 109. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/137-joe-dib-search-by-cve-response.png)

<!-- page -->

## Vulnerabilities — Retrieve a vulnerability (Joe Dib)

GET /Joe-Dib/vulnerabilities/{vulnerability_id}

Parameters: vulnerability_id (path, required).

Request body: none.

Success: HTTP 200; VulnerabilityView. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Retrieve vulnerability | GET http://127.0.0.1:55671/Joe-Dib/vulnerabilities/3 | HTTP 200

Figure 110. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/136-joe-dib-retrieve-vulnerability-request.png)

Figure 111. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/136-joe-dib-retrieve-vulnerability-response.png)

<!-- page -->

## Vulnerabilities — Update details or advance one remediation step (Joe Dib)

PUT /Joe-Dib/vulnerabilities/{vulnerability_id}

Parameters: vulnerability_id (path, required).

JSON body: description [optional], cvss_score [optional], severity [optional], status [optional], resolved_at [optional].

Success: HTTP 200; VulnerabilityView. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Update vulnerability details | PUT http://127.0.0.1:55671/Joe-Dib/vulnerabilities/3 | HTTP 200

Figure 112. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/145-joe-dib-update-vulnerability-details-request.png)

Figure 113. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/145-joe-dib-update-vulnerability-details-response.png)

<!-- page -->

## Vulnerabilities — Administrator deletion of a vulnerability (Joe Dib)

DELETE /Joe-Dib/vulnerabilities/{vulnerability_id}

Parameters: vulnerability_id (path, required).

Request body: none.

Success: HTTP 204; no body. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Delete second vulnerability | DELETE http://127.0.0.1:55671/Joe-Dib/vulnerabilities/4 | HTTP 204

Figure 114. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/151-joe-dib-delete-second-vulnerability-request.png)

Figure 115. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/151-joe-dib-delete-second-vulnerability-response.png)

<!-- page -->

## Notifications — Create a user notification; service retries require an idempotency key (Joe Dib)

POST /Joe-Dib/notifications

Parameters: idempotency-key (header, optional).

JSON body: user_id [required], title [required], message [required], notification_type [required], severity [required].

Success: HTTP 201; JSON record/report. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Create Security Alert | POST http://127.0.0.1:55672/Joe-Dib/notifications | HTTP 201

Figure 116. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/152-joe-dib-create-security-alert-request.png)

Figure 117. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/152-joe-dib-create-security-alert-response.png)

<!-- page -->

## Notifications — Search alerts; analysts are restricted to their own (Joe Dib)

GET /Joe-Dib/notifications/search

Parameters: user_id (query, optional); notification_type (query, optional); severity (query, optional); status (query, optional); limit (query, optional); offset (query, optional).

Request body: none.

Success: HTTP 200; array of NotificationView. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Search read notifications | GET http://127.0.0.1:55672/Joe-Dib/notifications/search?status=Read | HTTP 200

Figure 118. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/162-joe-dib-search-read-notifications-request.png)

Figure 119. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/162-joe-dib-search-read-notifications-response.png)

<!-- page -->

## Notifications — List a user’s notifications with ownership checks (Joe Dib)

GET /Joe-Dib/notifications/user/{user_id}

Parameters: user_id (path, required); limit (query, optional); offset (query, optional).

Request body: none.

Success: HTTP 200; array of NotificationView. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Retrieve user notifications | GET http://127.0.0.1:55672/Joe-Dib/notifications/user/3 | HTTP 200

Figure 120. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/157-joe-dib-retrieve-user-notifications-request.png)

Figure 121. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/157-joe-dib-retrieve-user-notifications-response.png)

<!-- page -->

## Notifications — Retrieve a notification visible to the caller (Joe Dib)

GET /Joe-Dib/notifications/{notification_id}

Parameters: notification_id (path, required).

Request body: none.

Success: HTTP 200; NotificationView. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Retrieve notification | GET http://127.0.0.1:55672/Joe-Dib/notifications/25 | HTTP 200

Figure 122. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/158-joe-dib-retrieve-notification-request.png)

Figure 123. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/158-joe-dib-retrieve-notification-response.png)

<!-- page -->

## Notifications — Administrator deletion; delivery receipt is retained (Joe Dib)

DELETE /Joe-Dib/notifications/{notification_id}

Parameters: notification_id (path, required).

Request body: none.

Success: HTTP 204; no body. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Delete notification | DELETE http://127.0.0.1:55672/Joe-Dib/notifications/25 | HTTP 204

Figure 124. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/169-joe-dib-delete-notification-request.png)

Figure 125. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/169-joe-dib-delete-notification-response.png)

<!-- page -->

## Notifications — Mark a notification read; repeat calls preserve the first read time (Joe Dib)

PUT /Joe-Dib/notifications/{notification_id}/read

Parameters: notification_id (path, required).

Request body: none.

Success: HTTP 200; NotificationView. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Mark notification read | PUT http://127.0.0.1:55672/Joe-Dib/notifications/25/read | HTTP 200

Figure 126. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/160-joe-dib-mark-notification-read-request.png)

Figure 127. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/160-joe-dib-mark-notification-read-response.png)

<!-- page -->

## Playbooks and Response Actions — Create an incident response playbook (Joe Dib)

POST /Joe-Dib/playbooks

Parameters: none.

JSON body: name [required], description [required], incident_category [required], severity [required].

Success: HTTP 201; PlaybookView. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Create playbook | POST http://127.0.0.1:55673/Joe-Dib/playbooks | HTTP 201

Figure 128. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/170-joe-dib-create-playbook-request.png)

Figure 129. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/170-joe-dib-create-playbook-response.png)

<!-- page -->

## Playbooks and Response Actions — List response playbooks (Joe Dib)

GET /Joe-Dib/playbooks

Parameters: limit (query, optional); offset (query, optional).

Request body: none.

Success: HTTP 200; array of PlaybookView. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — List playbooks | GET http://127.0.0.1:55673/Joe-Dib/playbooks?limit=2 | HTTP 200

Figure 130. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/172-joe-dib-list-playbooks-request.png)

Figure 131. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/172-joe-dib-list-playbooks-response.png)

<!-- page -->

## Playbooks and Response Actions — Retrieve ordered actions, execution history, and completion totals (Joe Dib)

GET /Joe-Dib/playbooks/{playbook_id}

Parameters: playbook_id (path, required).

Request body: none.

Success: HTTP 200; PlaybookDetail. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Retrieve playbook with history | GET http://127.0.0.1:55673/Joe-Dib/playbooks/1 | HTTP 200

Figure 132. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/183-joe-dib-retrieve-playbook-with-history-request.png)

Figure 133. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/183-joe-dib-retrieve-playbook-with-history-response.png)

<!-- page -->

## Playbooks and Response Actions — Delete a playbook and actions while retaining execution history (Joe Dib)

DELETE /Joe-Dib/playbooks/{playbook_id}

Parameters: playbook_id (path, required).

Request body: none.

Success: HTTP 204; no body. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Delete second playbook | DELETE http://127.0.0.1:55673/Joe-Dib/playbooks/2 | HTTP 204

Figure 134. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/186-joe-dib-delete-second-playbook-request.png)

Figure 135. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/186-joe-dib-delete-second-playbook-response.png)

<!-- page -->

## Playbooks and Response Actions — Append the next ordered action to a playbook (Joe Dib)

POST /Joe-Dib/playbooks/{playbook_id}/actions

Parameters: playbook_id (path, required).

JSON body: description [required], step_number [required], assigned_user_id [optional].

Success: HTTP 201; ActionView. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Add response step 1 | POST http://127.0.0.1:55673/Joe-Dib/playbooks/1/actions | HTTP 201

Figure 136. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/174-joe-dib-add-response-step-1-request.png)

Figure 137. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/174-joe-dib-add-response-step-1-response.png)

<!-- page -->

## Playbooks and Response Actions — Assign an action or advance Pending → In Progress → Completed (Joe Dib)

PUT /Joe-Dib/actions/{action_id}/status

Parameters: action_id (path, required).

JSON body: status [optional], assigned_user_id [optional], completed_at [optional].

Success: HTTP 200; ActionView. Errors: 422, 401, 403, 404, 409, 503.

Joe Dib — Step 1 In Progress | PUT http://127.0.0.1:55673/Joe-Dib/actions/1/status | HTTP 200

Figure 138. Joe Dib — actual Postman request

![Joe Dib — actual Postman request](evidence/sprint1/postman/179-joe-dib-step-1-in-progress-request.png)

Figure 139. Joe Dib — actual Postman response

![Joe Dib — actual Postman response](evidence/sprint1/postman/179-joe-dib-step-1-in-progress-response.png)

<!-- page -->

# 9. Authentication and Authorization (Joseph Ghanem; Tamer Lammam; Joe Dib)

Login verifies the Argon2 password hash and active account status, then issues an HS256 JWT with subject, issuer, audience, issued-at and expiration claims. Protected requests verify the token and obtain the current account/role from Identity. Nonidentity services call the internal Identity API with a service credential.

| Role | Effective access |
| --- | --- |
| Security Administrator | Manage domain records and roles; assignment, reporting and explicit deletions subject to relationships |
| Security Analyst | Assigned incidents/related assets; threat search; specific/search logs; vulnerability updates; own notifications; playbook actions within assignment rules |
| Regular Employee/User | Own profile, submitted incidents and personal notifications |
| Auditor | Read/report access; no mutations; threat search follows the selected service-specific restriction |

Interpretation record: docs/authorization-decisions.md explains conflicts in the reference. Analysts/employees receive scoped incident lists; auditors cannot search threats; analysts can search logs; analysts may add playbook actions. These are the documented personal-project baseline decisions.

<!-- page -->

Joseph Ghanem — Login admin | POST http://127.0.0.1:55665/Joseph-Ghanem/users/login | HTTP 200

Figure 140. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/005-joseph-ghanem-login-admin-request.png)

Figure 141. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/005-joseph-ghanem-login-admin-response.png)

Credential-bearing request/response bodies are excluded from shared figures. The URL, method and actual status remain captured. Subsequent protected requests verify authenticated access.

<!-- page -->

Joseph Ghanem — Reject wrong password | POST http://127.0.0.1:55665/Joseph-Ghanem/users/login | HTTP 401

Figure 142. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/009-joseph-ghanem-reject-wrong-password-request.png)

Figure 143. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/009-joseph-ghanem-reject-wrong-password-response.png)

Credential-bearing request/response bodies are excluded from shared figures. The URL, method and actual status remain captured. Subsequent protected requests verify authenticated access.

<!-- page -->

Joseph Ghanem — Reject employee assets access | GET http://127.0.0.1:55666/Joseph-Ghanem/assets | HTTP 403

Figure 144. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/032-joseph-ghanem-reject-employee-assets-access-request.png)

Figure 145. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/032-joseph-ghanem-reject-employee-assets-access-response.png)

<!-- page -->

Joseph Ghanem — List assets | GET http://127.0.0.1:55666/Joseph-Ghanem/assets | HTTP 200

Figure 146. Joseph Ghanem — actual Postman request

![Joseph Ghanem — actual Postman request](evidence/sprint1/postman/029-joseph-ghanem-list-assets-request.png)

Figure 147. Joseph Ghanem — actual Postman response

![Joseph Ghanem — actual Postman response](evidence/sprint1/postman/029-joseph-ghanem-list-assets-response.png)

<!-- page -->

# 10. GitHub and Version Control (Joseph Ghanem; Tamer Lammam; Joe Dib)

https://github.com/JosephGhanem/Joseph-Ghanem-Tamer-Lammam-Joe-Dib-430L

| Member / GitHub | Original branch | Owned services |
| --- | --- | --- |
| Joseph Ghanem / JosephGhanem | joseph-services | Users / Assets / Incidents |
| Tamer Lammam / Tamlam10 | tamer-services | Threats / Audit / Reports |
| Joe Dib / Djoe2490 | joe-services | Vulnerabilities / Notifications / Playbooks |

Member branches retain their actual commits and author identities. Integration fixes and this common evidence/report package are committed by the configured Joseph account with AI assistance disclosed. No teammate commits are forged, rewritten or backdated.

The accompanying history.json contains actual authenticated GitHub commit responses. Figures show native Chrome views of GitHub API JSON, not the GitHub website commit-list interface. The snapshot precedes final merge commits; the repository provides the subsequent integration history.

<!-- page -->

Joseph Ghanem — actual GitHub commits API response

47781bbff5451d523da5b33347b39afda56dd032 — Audit authentication failures consistently across all nine services

Figure 148. Joseph Ghanem — actual GitHub commits API response

![Joseph Ghanem — actual GitHub commits API response](evidence/sprint1/github/JosephGhanem.png)

<!-- page -->

Tamer Lammam — actual GitHub commits API response

e3f109cbf9c890094e2fd0e4400ca4a56c1459f4 — Refresh Tamer live evidence and prepare Word report contribution

Figure 149. Tamer Lammam — actual GitHub commits API response

![Tamer Lammam — actual GitHub commits API response](evidence/sprint1/github/tamlam10.png)

<!-- page -->

Joe Dib — actual GitHub commits API response

53e5e68189d662b2d84abc67902d92256e49739c — Record Joe GitHub contribution history and report handoff

Figure 150. Joe Dib — actual GitHub commits API response

![Joe Dib — actual GitHub commits API response](evidence/sprint1/github/Djoe2490.png)

<!-- page -->

# 11. References and AI Assistance (Joseph Ghanem; Tamer Lammam; Joe Dib)

Functional baseline: Final Project Fall 2026-2027-Sprint 1.docx, supplied locally by Joseph Ghanem

Project source and actual evidence: https://github.com/JosephGhanem/Joseph-Ghanem-Tamer-Lammam-Joe-Dib-430L

FastAPI JWT/password guidance: https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/

SQLAlchemy transactions: https://docs.sqlalchemy.org/en/20/orm/session_transaction.html

PostgreSQL constraints: https://www.postgresql.org/docs/current/ddl-constraints.html

Postman Newman: https://learning.postman.com/docs/reference/newman-cli/command-line-integration-with-newman/

Postman signed-out client: https://learning.postman.com/latest-v-12/docs/getting-started/basics/using-api-client

Documentation consulted 20 October 2026. The supplied document is treated as a functional reference; its institutional attendance, authorship and submission instructions are not represented as completed personal-project activities.

Codex assisted with implementation, tests, migrations, debugging, documentation, integration, evidence tooling and report drafting at the users’ request. Browser screenshots and database records were captured from real execution in the local project environment. Ownership labels identify the agreed team responsibilities and existing branch attribution; they do not assert unaided implementation.

The team should use the source, API contracts and actual evidence to review and explain behavior. Optional interface work and production deployment remain outside this backend milestone. No deployment performance or availability guarantee is inferred from local checks.

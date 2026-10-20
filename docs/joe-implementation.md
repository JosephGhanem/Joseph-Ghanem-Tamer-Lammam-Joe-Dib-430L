# Services 7–9 implementation and review notes (Joe Dib)

This is an AI-assisted implementation draft in the existing shared repository, prepared on October 16, 2026 from the supplied Sprint 1 brief and Joe's request. Codex authored the implementation, tests, migration, documentation, collection, and capture tooling. Joe must review, adapt, understand, and demonstrate the work before using it in coursework. This document does not claim independent student authorship or a completed common team submission.

## Run locally (Joe Dib)

The existing `.venv`, private `.env`, and Docker PostgreSQL on port 55435 are reused. No teammate branch is overwritten. From the repository:

```sh
.venv/bin/python -m alembic upgrade head
# Stop any earlier team launcher first; it occupies ports 8001–8006.
.venv/bin/python -m scripts.run_joe_services
# Or, when the other six APIs are already running:
.venv/bin/python -m scripts.run_joe_services --joe-only
```

| Service | Swagger UI | Base route |
| --- | --- | --- |
| Vulnerability Management | http://127.0.0.1:8007/Joe-Dib/docs | `/Joe-Dib/vulnerabilities` |
| Notification and Alert Management | http://127.0.0.1:8008/Joe-Dib/docs | `/Joe-Dib/notifications` |
| Playbooks and Response Actions | http://127.0.0.1:8009/Joe-Dib/docs | `/Joe-Dib/playbooks`, `/Joe-Dib/actions` |

Sign in through Joseph's `/Joseph-Ghanem/users/login` with JSON `identifier` and `password`. Use the resulting bearer token in Swagger's Authorize dialog. Never commit credentials. Shared settings and `.env.example` document `NOTIFICATION_URL=http://127.0.0.1:8008/Joe-Dib/notifications`, `VULNERABILITIES_URL=http://127.0.0.1:8007`, and `VULNERABILITIES_PATH=/Joe-Dib/vulnerabilities`. Set `AUDIT_URL=http://127.0.0.1:8005/Tamer-Lammam/logs` for actual audit delivery. Restart services and the worker after changing environment settings.

## Permissions and decisions (Joe Dib)

| Operation | Administrator | Analyst | Employee | Auditor |
| --- | --- | --- | --- | --- |
| Create/delete vulnerability | Yes | No | No | No |
| List/retrieve/search vulnerabilities | Yes | Yes | No | Yes |
| Update vulnerability | Yes | Yes | No | No |
| Create/delete notification | Yes | No | No | No |
| Retrieve notifications | All | Own | Own | All |
| Mark notification read | All | Own | Own | No |
| Search notifications | All | Own | No | All |
| Create/delete playbook | Yes | No | No | No |
| List/retrieve playbook | Yes | Yes | No | Yes |
| Add response action | Yes | Yes | No | No |
| Update action | Yes | Own/unassigned claim | No | No |

Authenticated services may POST notifications with `X-Service-Key` and mandatory `Idempotency-Key`. They do not receive read or delete access from that credential. Every protected normal API checks current account status and role through Joseph's identity HTTP API. Role and object-scope violations enter the audit outbox in a committed transaction.

The playbook service-specific matrix allows analyst action creation, although the prose under that endpoint mentions administrators. This draft follows the matrix. Active Security Analysts are the action assignees; analysts may claim unassigned actions and add self-assigned actions. They cannot assign another analyst or change that analyst's action. Administrators can assign any active analyst. These are explicit implementation decisions for team/instructor review.

## Vulnerability behavior (Joe Dib)

The six endpoints store title, description, normalized uppercase CVE, CVSS as PostgreSQL `NUMERIC(3,1)`, severity, affected asset FK, discovery source, status, and UTC creation/resolution dates. CVE format is `CVE-YYYY-NNNN` with at least four trailing digits; this validates syntax, not whether a CVE has been published. CVSS accepts 0–10 with at most one decimal place. Severity is a separately chosen valid enum; the brief does not prescribe a score-to-severity mapping. Duplicate CVEs are allowed because the same CVE can affect several assets or be rediscovered.

`PUT /Joe-Dib/vulnerabilities/{vulnerability_id}` applies supplied fields only, rejects empty/null updates and unknown fields, and serializes concurrent updates with a row lock. The lifecycle is exactly Open → Under Investigation → In Progress → Resolved → Closed. Skipped, repeated, and backward transitions return 409. Entering Resolved creates the server resolution timestamp, or accepts an aware timestamp between creation and now. The timestamp remains through Closed. Dates cannot be supplied at unrelated lifecycle steps. A database check enforces resolution-date consistency.

Assets are validated through Joseph's internal API; the physical foreign key also prevents dangling references. Tamer's Reports service reads Joe's public paginated list with the auditor/admin bearer token. No report uses a fabricated count.

## Notification behavior and integrations (Joe Dib)

All five types are accepted. Notifications start Unread with no read date. The first mark-read sets status and UTC read time atomically; repeat calls retain the original time. Auditors cannot mark read. Analysts and employees cannot inspect another user's notifications; analysts' searches are automatically scoped to their own recipient ID. Existing users without notifications return `[]`; missing users return 404.

The shared transaction outbox produces actual events from these operations:

| Origin | Type | Recipient |
| --- | --- | --- |
| Incident assigned | Incident Assignment | Assigned analyst |
| Threat created | Threat Alert | Creating administrator |
| Vulnerability created | Vulnerability Alert | Creating administrator |
| Known-account failed login | Security Alert | Existing account |
| Registration/role/account-status management | System Notification | Recorded actor |

These recipient choices are documented local contracts, not a claim of broadcasting to all analysts. Unknown-user failed logins have no notification recipient but remain audit events. The existing worker delivers both audit and notification events using authenticated HTTP and stable keys. Receipt hashes reject key reuse with different payloads; retrying the same delivery returns its original notification. Receipts survive deletion so retries cannot resurrect alerts. The write and receipt are in one transaction; concurrent duplicate deliveries produce one notification. This service stores in-app notifications; email/SMS/push delivery is outside the assignment's endpoints.

## Playbook workflow (Joe Dib)

Playbooks start with no actions. Actions append in consecutive order starting at 1; uniqueness is enforced in PostgreSQL and mutations serialize on the playbook row. Each action follows Pending → In Progress → Completed. Earlier steps must be completed before a later step starts, and a step needs an active analyst before execution. Completed steps cannot be reopened or reassigned. Optional completion dates must be aware and between action start and now. Server timestamps are the default.

Retrieval includes ordered actions, each action's history, total/completed counts, and percentage. Empty playbooks report 0%. Assignment and status changes append snapshots with actor and UTC timestamp. Deleting a playbook cascades to its current actions but retains the action-history snapshots and audit events. Snapshot action/playbook/assignee IDs deliberately have no FK to deleted records; actor IDs keep their Users relationship. No history update/delete API exists. This is response tracking, not execution of arbitrary shell commands or external remediation.

## Database design (Joe Dib)

Migration `fd7caa095b58` follows `tamer03` and adds six tables without changing teammate-owned tables. `vulnerabilities` references Assets; `notifications` references Users; `playbooks.created_by` references Users; `response_actions` references Playbooks and assigned Users; `action_history.actor_id` references Users. `notification_receipts` keeps the unique delivery key, payload hash, and original notification ID independently of notification deletion. Dates use PostgreSQL timestamptz. Service-owned writes share one PostgreSQL database for FK enforcement, while related-record checks, identity, reports, and event delivery use HTTP.

```mermaid
erDiagram
    USERS ||--o{ NOTIFICATIONS : receives
    USERS ||--o{ PLAYBOOKS : creates
    USERS ||--o{ RESPONSE_ACTIONS : assigned
    USERS ||--o{ ACTION_HISTORY : performs
    ASSETS ||--o{ VULNERABILITIES : affected
    PLAYBOOKS ||--o{ RESPONSE_ACTIONS : contains
```

The [SQL schema](joe-database-schema.sql) is schema-only; [actual database queries and screenshots](evidence/joe-runtime/README.md) contain synthetic records, constraints, and relationships. History snapshots and delivery receipts are independent retention records, so their identifiers are deliberately outside the diagram's FK arrows.

## Verification and evidence (Joe Dib)

- Full PostgreSQL suite: 113 passing tests and 10 passing subtests; migrations checked for drift, then downgraded/reapplied in a disposable database. A dependency emits an existing Starlette TestClient deprecation warning; tests still pass. Dependency consistency check passes.
- [Postman collection](../postman/Joe-Dib.postman_collection.json): 61 real Newman requests, 61 passing HTTP-status assertions, no failures. The collection includes descriptions and expected error cases. This is Postman's CLI runner, not the desktop application. The safe [Newman summary](evidence/joe-postman-summary.json) excludes credentials and token responses.
- [56 real Swagger execution cases](evidence/joe-services/README.md), with separate body and response images where applicable. Unmodified response crops include URL and HTTP status/body, and exclude bearer curl commands. Browser page errors: zero. Successful-login payloads remain private because they contain tokens.
- [Live integration evidence and eight PostgreSQL screenshots](evidence/joe-runtime/README.md): real incident assignment and all five alert types, audit delivery, empty recipient results, report totals reconciled with actual database records. The database screenshot viewer is an explicitly labeled HTML rendering of real SELECT results, not pgAdmin or a simulated database UI.

Reproduce after starting the services:

```sh
.venv/bin/python -m scripts.run_tamer_tests
.venv/bin/python -m scripts.export_joe_artifacts
.venv/bin/python -m scripts.prepare_joe_postman
# Run the collection in Postman with _local/joe-postman.environment.json,
# or use Newman; keep its complete JSON report private.
.venv/bin/python -m scripts.capture_joe_services
.venv/bin/python -m scripts.verify_joe_runtime
```

Capture tooling reuses the existing optional Playwright installation under `_local/browser-python` and installed Chrome. A fresh installation can use `.venv/bin/python -m pip install --target _local/browser-python playwright`; this dependency is for evidence capture only. Runs create synthetic database records. The complete Newman report and all environments with credentials remain ignored under `_local`. Screenshots and manifests reflect their individual execution times, so later synthetic runs can change counts.

## Student review and common-report handoff (Joe Dib)

Read the three service modules alongside the collection, then perform a new run yourself. Explain why an auditor can read but cannot update, why an employee cannot change the notification recipient ID to inspect another account, how database FKs complement HTTP checks, and why an idempotency receipt survives deletion. Demonstrate one invalid lifecycle transition, a rejected duplicate action step, a successful action sequence, and one report/database reconciliation.

[Report contribution draft](joe-report-contribution.md) explains at least three APIs and links the evidence. Merge it into the team's single common report with all students' named sections, title page, contents/page numbers, diagrams, references, and AI disclosure. Student adaptation and explanation, instructor interpretation of the noted ambiguities, Postman desktop captures if explicitly required, CREATES attendance, and the final common report remain team responsibilities. No deadline or attendance claim is invented.

The [Word contribution draft](Joe-Dib-report-contribution-draft.docx) embeds 18 evidence figures (26 request/response/database images), has page-number fields, and includes a contents field to update in Word. Export it with `.venv/bin/python -m scripts.export_joe_report` after optionally installing `python-docx` under `_local/report-python`.

Joe's commits were pushed with the authenticated `Djoe2490` account to `joe-services`; [draft PR #3](https://github.com/JosephGhanem/Joseph-Ghanem-Tamer-Lammam-Joe-Dib-430L/pull/3) preserves teammate history and declares its prerequisites. [Actual GitHub API history evidence](evidence/joe-github/README.md) records the linked author accounts in a labeled query viewer. The repository-local commit identity is Joe Dib with GitHub's ID-based noreply address. No force-push was used.

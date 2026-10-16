# Common report contribution draft (Joe Dib)

AI-assisted draft for Joe to review and rewrite after personally running and explaining the system. Source: the supplied *Final Project Fall 2026-2027-Sprint 1.docx*. This is Joe's contribution material, not the team's final report. Insert the following sections into the team's common document and preserve the full name beside each section title.

## Vulnerability Management (Joe Dib)

The service records vulnerabilities against organizational assets and tracks remediation. `POST /Joe-Dib/vulnerabilities` requires an authenticated Security Administrator. For example, the Postman collection submits a synthetic CVE, CVSS 9.1, Critical severity, and an existing asset ID. Pydantic validates the input, Joseph's Assets API verifies the related asset, and a PostgreSQL foreign key enforces the relationship at commit. The response is HTTP 201 with the persisted ID, Open status, and server creation date. Creation also queues an audit record and a vulnerability alert to the creating administrator.

`PUT /Joe-Dib/vulnerabilities/{vulnerability_id}` allows an administrator or analyst to update the documented fields. It locks the row and permits only the next lifecycle step: Open, Under Investigation, In Progress, Resolved, Closed. The actual screenshot sequence includes a rejected Open-to-Closed request followed by successful sequential transitions and a persisted resolution date. CVSS is stored as a decimal, severity as a constrained value, and dates as aware timestamps. An auditor can list/retrieve/search records but cannot update them; employees have no vulnerability access.

The service's paginated list supplies actual records to Tamer's vulnerability report through HTTP. The live verification script checks that the returned total equals `SELECT count(*) FROM vulnerabilities`. See [API documentation](joe-api-reference.md), [Swagger evidence](evidence/joe-services/README.md), and [database evidence](evidence/joe-runtime/README.md).

## Notification and Alert Management (Joe Dib)

`POST /Joe-Dib/notifications` accepts administrators and authenticated services. Service requests require both a service key and an idempotency key. A receipt hash binds the key to its payload. Repeated deliveries return the same accepted notification; different data with the same key returns 409. Retaining receipts after deletion prevents retrying a delivered event from creating a new alert.

`PUT /Joe-Dib/notifications/{notification_id}/read` authenticates the caller, verifies the permitted role and recipient ownership, locks the notification, and sets Read with a UTC read date on the first call. Repeated calls preserve the first timestamp. The returned before/after states appear in the evidence. Auditors cannot change read state. Analysts and employees cannot read another account's alerts. An analyst's search is scoped to the authenticated ID even if the user filter is omitted.

Actual live triggers include incident assignment, threat registration, vulnerability registration, a failed login to a known account, and account management. The worker reads transactional outbox events and posts them to the service over HTTP. Delivery tracking is separate from user read status: an accepted notification can remain Unread. No email/SMS delivery is claimed.

## Security Playbooks and Response Actions (Joe Dib)

`POST /Joe-Dib/playbooks/{playbook_id}/actions` appends the next consecutive step to an existing playbook. Administrators may assign an active analyst; analysts may add self-assigned steps. A unique database constraint prevents duplicate step numbers, and a parent-row lock serializes concurrent changes. The brief's role matrix permits analyst creation, despite narrower wording in the endpoint description; this interpretation is explicit in the implementation notes.

`PUT /Joe-Dib/actions/{action_id}/status` advances Pending → In Progress → Completed, checks the active assignee, and refuses execution before earlier steps are completed. Entering Completed sets a valid completion timestamp. History records capture original and new status, actor, assignee, description, step number, and timestamp. Playbook retrieval returns ordered actions, their history, and completion counts/percentage. The screenshots show two completed actions and the retained history. Deleting a playbook removes current actions while keeping history snapshots and audit events.

This implements structured manual response tracking. It does not run external remediation commands.

## Database, Authentication, and Validation (Joe Dib)

The new tables and relationships appear in the [implementation diagram](joe-implementation.md) and [schema SQL](joe-database-schema.sql). A single additive Alembic revision extends the existing team migration chain. Foreign keys relate vulnerabilities to assets, notifications to users, playbooks to their creator, and actions to playbooks and assignees. History and receipt IDs intentionally survive deletion of the objects they describe.

Joseph's login mechanism issues a signed expiring bearer token. Joe's services call the identity API for current account and role validation; callers cannot supply trusted roles through their request bodies. Shared errors return `status` and `message`, with field errors for invalid input. Role and object-scope rejections are recorded in the audit outbox. Tests exercise malformed CVEs, out-of-range scores, missing records, unknown fields, empty updates, lifecycle violations, ownership violations, and concurrent duplicate deliveries.

## Verification and Version Control (Joe Dib)

The verification run passed 113 PostgreSQL tests and 10 subtests, including the earlier team functionality. Newman executed 61 requests with no failed assertions. Real browser captures contain 56 Swagger execution cases and eight explicitly labeled database-query views. The full Newman report is private because successful login responses contain credentials; the shared summary exposes only names, statuses, and assertion results. These are Newman and Swagger evidence, not Postman desktop screenshots. The team should obtain desktop evidence if the instructor requires that exact interface.

Work belongs on `joe-services` in the existing shared repository; teammate history is retained through a fast-forward from the current local team implementation. Use the actual branch commits and draft PR as GitHub evidence after pushing. No independent-authorship claim follows from a commit's account identity.

The work was pushed through the authenticated Djoe2490 account, and draft PR #3 is open: https://github.com/JosephGhanem/Joseph-Ghanem-Tamer-Lammam-Joe-Dib-430L/pull/3 . Actual linked commit-author data and a labeled GitHub API history screenshot are under docs/evidence/joe-github. Earlier Joseph and Tamer commits retain their original authorship.

## References and AI Assistance (Joe Dib)

- Supplied Sprint 1 assignment document, reviewed October 16, 2026.
- Existing team architecture, schemas, and API integration contracts in this repository.
- FastAPI documentation: https://fastapi.tiangolo.com/
- SQLAlchemy documentation: https://docs.sqlalchemy.org/
- Pydantic documentation: https://docs.pydantic.dev/
- Postman Newman documentation: https://learning.postman.com/docs/collections/using-newman-cli/command-line-integration-with-newman/
- Codex authored the draft service code, migration, tests, API exports, Postman collection, documentation, and execution scripts at the user's request. Codex ran the local verification and captured actual responses and database query output. Joe must review, adapt, explain, and personally demonstrate the work. These materials must not be represented as an independently written student solution.

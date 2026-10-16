# Implementation and review notes (Tamer Lammam)

AI-assisted implementation draft for student review and adaptation. Tamer chose the indicator validation policy and the service-specific permission matrices during implementation. Codex wrote the implementation, tests, scripts, and documentation. The assignment prohibits handing in a complete AI-generated solution: this draft is not a claim of independent student authorship or submission readiness. Tamer must review, adapt, understand, and demonstrate the work under the course rules.

## Current functionality (Tamer Lammam)

All 18 required routes have handlers under `/Tamer-Lammam`. Threats and Audit Logging have persisted, protected APIs. All six reports aggregate real running service data. The vulnerability report reads Joe’s authenticated API at http://127.0.0.1:8007/Joe-Dib/vulnerabilities. All 18 required endpoints have successful live execution evidence, with vulnerability totals and groups independently compared against PostgreSQL.

| Service | Port | Swagger |
| --- | --- | --- |
| Threat Intelligence | 8004 | http://127.0.0.1:8004/Tamer-Lammam/docs |
| Security Audit Logging | 8005 | http://127.0.0.1:8005/Tamer-Lammam/docs |
| Security Reports | 8006 | http://127.0.0.1:8006/Tamer-Lammam/docs |

See [all endpoint definitions and schemas](tamer-api-reference.md), [the Postman collection](../postman/Tamer-Lammam.postman_collection.json), [actual screenshots](evidence/tamer-services/README.md), and [sanitized runtime/database verification](evidence/tamer-runtime.json). Historical learning-example evidence remains separately labeled.

## Run the implementation (Tamer Lammam)

```sh
# For fresh clones only:
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock.txt
.venv/bin/python -m scripts.setup_tamer_environment
docker compose -f compose.tamer.yaml up -d --wait

# Existing setups: preserve .env and ensure its AUDIT_URL is
# http://127.0.0.1:8005/Tamer-Lammam/logs for local automatic audit delivery.
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m alembic check
.venv/bin/python -m scripts.seed_demo
.venv/bin/python -m scripts.run_tamer_services
```

The setup generates private random credentials in ignored `.env`; demo credentials stay in ignored `_local/`. Do not publish either directory or the full Newman report. The default launcher starts all nine team services and the event-delivery worker. Use `--tamer-only` when Joseph’s and Joe’s dependencies run separately, or `--without-joe` when only Joe’s three services run separately, with matching private development configuration. Ctrl-C stops the group. The old practice application also uses port 8004, so stop it before starting the actual services.

The worker polls once per second and sends committed outbox events to the configured audit API. Invalid delivery or an unavailable endpoint retains events for retry. Delivery is at least once, so ingestion deduplicates the stable `Idempotency-Key`. Joe’s real notification service receives notification outbox deliveries when `NOTIFICATION_URL` is configured; the setup now provides its confirmed local endpoint. The shared development service key must be exchanged privately, never in a commit.

Generate private Postman environments with `.venv/bin/python -m scripts.prepare_tamer_postman`. Import `_local/tamer-postman.environment.json` into Postman desktop and select it before running the collection. It is a private development/test environment, including the internal service key for delivery tests, and must not be distributed to public clients. The Docker variant is `_local/tamer-postman.docker.environment.json`. Reset `run_id`, `event_time`, `hash_indicator`, and `ip_indicator` before repeating a desktop run; regenerating these private environments resets the run too.

Run the Docker variant with the services running:

```sh
docker run --rm \
  --mount "type=bind,source=$PWD/postman,target=/etc/newman,readonly" \
  --mount "type=bind,source=$PWD/_local,target=/private-local" \
  postman/newman:alpine run Tamer-Lammam.postman_collection.json \
  -e /private-local/tamer-postman.docker.environment.json --delay-request 100 \
  --reporters cli,json --reporter-json-export /private-local/tamer-newman-private.json
```

The collection creates synthetic records and deliberately exercises rejected operations. The full report stays private; `scripts.verify_tamer_runtime` exports sanitized actual statistics and reconciles reports with the database. `scripts.capture_tamer_services` captures real Swagger requests/responses with bearer headers outside the crops. Export the current public API artifacts with `scripts.export_tamer_artifacts`.

For report sources, set `THREATS_URL` and `LOGS_URL` if they run elsewhere. The confirmed local vulnerability defaults are `VULNERABILITIES_URL=http://127.0.0.1:8007` and `VULNERABILITIES_PATH=/Joe-Dib/vulnerabilities`. Joe’s list API accepts the forwarded authorized token and returns a JSON array with integer `id`, string `severity`, string `status`, and `limit`/`offset` pagination up to 200 records per page. Explicitly blank or unavailable sources still produce a meaningful 503, covered by negative tests.

## Threat Intelligence design (Tamer Lammam)

Records contain `id`, `threat_type`, `threat_value`, `description`, `severity`, `source`, and UTC `date_added`. Required strings reject empty/whitespace-only values and unknown fields. Types are IP Address, Domain, File Hash, Malware Signature, Other indicators. Severity is Low, Medium, High, Critical.

Tamer selected bare domains and MD5/SHA-1/SHA-256 hashes. IP addresses are parsed and canonicalized, with scope identifiers and networks rejected. Domains reject URLs/paths/ports, use IDNA normalization, lowercase, and one optional trailing dot; IP literals use the IP threat type instead. Hashes require 32, 40, or 64 hexadecimal characters and normalize to lowercase. Hash validation concerns indicator syntax; MD5/SHA-1 here are not password-storage choices. Malware signatures and other indicators are nonempty bounded strings.

`POST /Tamer-Lammam/threats` validates input, checks the current administrator identity through Joseph's API, inserts the threat, and queues its audit event in one database transaction. PostgreSQL enforces uniqueness of `(threat_type, threat_value)` after normalization, so concurrent duplicate attempts produce one 201 and one 409. Changing the indicator identity is not allowed through the update API: `PUT` accepts only description, severity, and source, rejects nulls/empty updates, and records changes. `DELETE` records deletion in the same transaction.

`GET /threats` and specific retrieval allow Administrator, Analyst, Auditor. Writes allow Administrator only. Search allows Administrator and Analyst, combines type/value/severity/source filters, and precedes the dynamic ID route. Typed searches normalize indicator values; value-only searches are exact against stored canonical text. Source matching is literal substring matching, with wildcard escaping. Employees cannot access threats.

## Security Audit Logging design (Tamer Lammam)

Records contain `id`, nullable `user_id` referencing Users, historical `original_user_id`, `action`, `description`, timezone-aware `timestamp`, `severity`, and `related_service`. Severity is Information, Warning, Error, Critical. Known user references use `RESTRICT` on deletion, preserving their historical identity. Unknown actors, including failed logins for an unknown username, use null. If a trusted queued event arrives after its actor was deleted, the FK stays null while `original_user_id` preserves that actor number; historical searches still find it. Original description spacing is preserved. No update endpoint exists, and a PostgreSQL trigger rejects direct UPDATE statements too.

`POST /Tamer-Lammam/logs` accepts administrator-created records or authenticated service deliveries. Administrators must identify a real user and supply a description; the timestamp comes from the server. Internal deliveries use `X-Service-Key`, require `Idempotency-Key`, and retain the original aware timestamp and description, including Joseph's intentionally empty automatic descriptions. Creating a log does not recursively generate another ingestion event.

The `audit_receipts` table stores retry keys, payload hashes, and original log IDs. A retry of the same payload returns 200 without another log; using the key for a different payload returns 409. Receipts survive administrator deletion: retrying a deleted event returns `already_processed` and does not resurrect it. Concurrent delivery is tested against the actual unique-key constraint.

Administrators can create, list, retrieve, search, delete, and retrieve logs by user. Auditors can list/retrieve/search and retrieve by user. Analysts can retrieve individual logs and search, but cannot list all, create, delete, or retrieve by user. Employees have no access. Search combines user, UTC date, exact action, severity, and service. Existing users without logs return an empty list; unknown users without historical records return 404. Authorized deletion queues a separate deletion event. API authorization controls deletion; the shared development database account remains privileged, so production database privileges are a separate infrastructure concern.

Automatic events come from Joseph's transactional outbox and Tamer's threat writes and permission checks. Real runtime verification checks successful/failed login, user creation/deletion, role changes, permission violations, asset changes, incident creation, and threat creation/update/deletion. Suspended accounts and changed roles are checked fresh through the identity API on protected calls. Missing/invalid authentication to Tamer services also records a safe rejection event without tokens or request bodies.

## Security Reports design (Tamer Lammam)

Administrator and Auditor may generate all reports; Analyst and Employee are denied. Reports forward the user's bearer token to authorized source APIs. They fetch every page, reject malformed/repeated pages, and fail explicitly on unavailable or denied sources. They do not read other service tables directly. Database queries in the separate verification script are only for independently checking actual results.

- Summary: users, assets, incidents, literal Open incidents, total/critical threats, and ten most recent activities.
- Incidents: total and distributions by severity/status.
- Assets: total, critical assets, distribution by type.
- Threats: total, distributions by severity/type, ten most recently added indicators ordered by timestamp then ID.
- Vulnerabilities: total, distributions by severity/status, critical vulnerabilities collected from Joe’s live API.
- Activity: total audit activities, successful/failed login counts, combined login attempts, and the ten most frequent actions with deterministic ordering.

`GET /reports/activity` demonstrates aggregation: fetch all log pages, count `login_succeeded` and `login_failed`, and group actual actions. A source error produces 503 rather than a fabricated empty dataset. Empty successful responses legitimately produce zero totals. Each report includes its UTC generation time; cross-service reads are not an atomic distributed snapshot.

## Database design (Tamer Lammam)

```mermaid
erDiagram
    USERS o|--o{ LOGS : known_actor
    THREATS {
        int id PK
        string threat_type
        string threat_value
        string description
        string severity
        string source
        datetime date_added
    }
    LOGS {
        int id PK
        int user_id FK
        int original_user_id
        string action
        string description
        datetime timestamp
        string severity
        string related_service
    }
    AUDIT_RECEIPTS {
        string key PK
        string payload_hash
        int log_id
    }
```

Uniqueness applies to the pair of threat type and value, not to either column separately. Receipts deliberately retain an integer historical log ID without an FK, so deletion cannot remove delivery history. Revisions `tamer01`, `tamer02`, and `tamer03` extend Joseph's `2bb43dc99c8d` in sequence; no Joseph table definition is changed. Reports require no table. An [actual schema-only PostgreSQL export](tamer-database-schema.sql) accompanies the migrations and runtime schema evidence. Tests exercise upgrade, schema comparison, downgrade, and re-upgrade only in a disposable database.

## Verification and evidence (Tamer Lammam)

The integrated local suite passed 115 tests and 10 subtests. Postman’s Newman runner executed 63 actual requests and 65 assertions with zero failures. It creates real synthetic findings through Joe’s API and verifies a successful vulnerability report. All 18 required endpoints now have successful live executions. Unit tests retain explicit source-failure cases and simulated transport tests, while separate live checks compare actual report totals, severity groups, status groups, and critical counts against PostgreSQL. One upstream TestClient deprecation warning remains; the team dependency lock is preserved.

The suite covers normalization, duplicate concurrency, SQL constraint enforcement, role matrices, suspended/invalid authentication, immutable log updates, concurrent retry deduplication, deletion receipts, filters, unknown actors, report pagination, and source failures. Optional browser dependencies in `_local/` are excluded from test discovery.

Runtime evidence records actual database counts/schema/sample records, report responses, event action counts, and rejection of a direct log update. Swagger screenshots record real executions with captions and route/status metadata. They are not Postman desktop screenshots. The full private Newman report contains credentials and must stay local; the committed summary exports statuses and aggregate statistics only.

## Review and remaining team work (Tamer Lammam)

Tamer selected the service-specific matrices: auditors cannot search threats; analysts may search logs. This resolves implementation policy for this branch, but the assignment's conflicting general descriptions still merit instructor confirmation. Joseph should review the migration chain, identity integration, null-actor behavior, outbox delivery, and the current role-policy assumptions. Joe’s completed commits through 53e5e68 are integrated into this branch with their authorship preserved. His real vulnerability API is connected and verified; there is no remaining implementation dependency on that source.

Before submission, Tamer needs to explain the three worked API examples above, review/adapt the AI-authored implementation, execute the collection personally, capture the required Postman/database evidence, and integrate these assigned sections into the common report with actual contribution history and AI disclosure. Team CREATES attendance and the final submission remain student/team tasks. No completed student demonstration or course-policy approval is asserted here.

## References and AI disclosure (Tamer Lammam)

- Official supplied assignment: `Final Project Fall 2026-2027-Sprint 1.docx`.
- [Pydantic validators](https://docs.pydantic.dev/latest/concepts/validators/).
- [SQLAlchemy transactions](https://docs.sqlalchemy.org/en/21/orm/session_transaction.html).
- [PostgreSQL trigger functions](https://www.postgresql.org/docs/17/plpgsql-trigger.html).
- [FastAPI documentation](https://fastapi.tiangolo.com/).
- Joseph's existing shared architecture, identity service, event outbox, and integration contracts in this repository.

Codex authored these implementation changes and verification tooling with Tamer's direction on validation and permissions. The screenshots and runtime data come from actual execution in Tamer's environment. Authorship, simulated unit-test sources, and live results are distinguished explicitly.

## Common report contribution (Tamer Lammam)

An editable [Word contribution draft](Tamer-Lammam-report-contribution-draft.docx) includes these assigned sections, the model-based schema diagram, and actual request/response figures. Integrate it with Joseph’s and Joe’s contributions into the one common report, update its table of contents in Word, and review/adapt the AI-authored content before submission. Generate it again with `.venv/bin/python -m scripts.export_tamer_report`; optional tooling is installed privately in `_local/report-python` and `_local/browser-python`.

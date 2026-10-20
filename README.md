# Security Incident Detection and Response Management

A personal group project by Joseph Ghanem, Tamer Lammam, and Joe Dib. The supplied Sprint 1 document is the functional reference. The existing repository name is retained.

All nine independent FastAPI services are implemented with the agreed split: Joseph Ghanem owns Users/Assets/Incidents, Tamer Lammam owns Threat Intelligence/Audit/Reports, and Joe Dib owns Vulnerabilities/Notifications/Playbooks. AI assistance and actual branch attribution are disclosed in [contributions](docs/contributions.md).

The shared Sprint 1 package is the [common Word report](docs/Sprint-1-Common-Team-Report.docx), [readable report source](docs/sprint1-common-report.md), [187-case Postman evidence gallery](docs/evidence/sprint1/README.md), [authorization decisions](docs/authorization-decisions.md), and [seven-week roadmap](docs/project-roadmap.md). This is the backend milestone; the optional interface, production deployment and later release work remain planned.

Verification: **147 PostgreSQL tests and 10 subtests pass under both UTC and Beirut defaults; 68 live integration checks pass; 187 Postman UI requests and 187 Newman requests / 189 assertions pass.** All nine services audit rejected authentication without storing credentials. Domain writes, audit/notification delivery, replay protection and real outage recovery are checked. See the [integration record](docs/team-integration-fixes.md).

Run `python -m scripts.run_joe_services` for all nine APIs and the outbox worker. Apply migrations first. Personal branches and older contribution drafts remain in the repository as history; the common report above is the current team deliverable.

## Run on macOS

Use the host-PostgreSQL setup below, or Tamer's isolated Docker PostgreSQL database on port 55435 described in [his implementation notes](docs/tamer-implementation.md). With the Docker setup, use `.venv/bin/python -m scripts.run_tamer_tests` to select its database credentials for tests. See [Tamer's API reference](docs/tamer-api-reference.md), [actual service screenshots](docs/evidence/tamer-services/README.md), and [Postman collection](postman/Tamer-Lammam.postman_collection.json). The [Tamer Word contribution draft](docs/Tamer-Lammam-report-contribution-draft.docx) and refreshed vulnerability report evidence remain available for the common report.

From this repository directory:

```sh
python3.13 -m venv .venv  # fresh clones only
source .venv/bin/activate
python -m pip install -r requirements.lock.txt

# Fresh setups only: PostgreSQL must already be running and the local
# macOS database account must have permission to create roles/databases.
python scripts/setup_local_database.py
python -m alembic upgrade head

# Choose ONE account setup:
python -m scripts.create_admin  # interactive, hidden password input
# Or create synthetic demo accounts with generated credentials:
python -m scripts.seed_demo

python -m scripts.run_joe_services  # all nine services and the delivery worker
```

Existing workspaces should keep their `.env` and run `python -m alembic upgrade head` for the added team tables. Check that `AUDIT_URL=http://127.0.0.1:8005/Tamer-Lammam/logs` and `NOTIFICATION_URL=http://127.0.0.1:8008/Joe-Dib/notifications` are set in `.env`; the original Joseph-only setup did not include them. Fresh setup now writes both URLs. Start one copy of the nine-service launcher. `scripts.run_services` remains available for Joseph's three services only.

| Service | Port | Interactive API documentation |
| --- | --- | --- |
| Users and Identity | 8001 | http://127.0.0.1:8001/Joseph-Ghanem/docs |
| Assets | 8002 | http://127.0.0.1:8002/Joseph-Ghanem/docs |
| Incidents | 8003 | http://127.0.0.1:8003/Joseph-Ghanem/docs |
| Threat Intelligence | 8004 | http://127.0.0.1:8004/Tamer-Lammam/docs |
| Security Audit Logging | 8005 | http://127.0.0.1:8005/Tamer-Lammam/docs |
| Security Reports | 8006 | http://127.0.0.1:8006/Tamer-Lammam/docs |
| Vulnerabilities | 8007 | http://127.0.0.1:8007/Joe-Dib/docs |
| Notifications | 8008 | http://127.0.0.1:8008/Joe-Dib/docs |
| Playbooks | 8009 | http://127.0.0.1:8009/Joe-Dib/docs |

Joseph's routes use `/Joseph-Ghanem`; Tamer's use `/Tamer-Lammam`; Joe's use `/Joe-Dib`. Sign in with `POST /Joseph-Ghanem/users/login` using JSON `identifier` (username or email) and `password`; send the returned token as `Authorization: Bearer <token>`. Passwords need at least 12 characters, uppercase, lowercase, a digit, and a symbol.

Generated demo credentials and a ready-to-import Postman environment are in `_local/demo-credentials.json` and `_local/postman.environment.json`. These files are ignored by Git. `.env` holds the generated database and service credentials, also ignored. Do not share these files or the full Newman report publicly.

## Verify

```sh
python -m pip check
python -m scripts.run_tests       # disposable PostgreSQL database; development records untouched
TEST_DATABASE_TIMEZONE=UTC python -m scripts.run_tests  # also verify UTC defaults
python -m scripts.check_team_integration  # all nine APIs on disposable DB/ports
python -m scripts.smoke_test      # requires running services and demo accounts; adds synthetic records
python -m scripts.deliver_events  # pending integrations stay queued while URLs are blank
```

Import `postman/Joseph-Ghanem.postman_collection.json` and the private local environment into Postman; select the environment and run folders in order. The collection includes 63 requests with expected-status assertions. It creates synthetic data and deliberately exercises errors. All three collections were executed with Newman's CLI runner and their 187 requests were also sent through the signed-out Postman desktop UI. Genuine figures are in docs/evidence/sprint1/postman. The signed-out lightweight client supports sending requests; importing complete collections/environments uses an account or Newman.

For a fresh Newman setup without a global installation:

```sh
npm install --prefix _local/newman --no-audit --no-fund newman
_local/newman/node_modules/.bin/newman run postman/Joseph-Ghanem.postman_collection.json \
  -e _local/postman.environment.json
```

## Design and handoff

- [API reference](docs/api-reference.md), with field definitions in the exported OpenAPI JSON files.
- [Architecture and database design](docs/architecture.md).
- [Team integration contracts](docs/integration-contracts.md).
- [Implementation report and actual verification](docs/implementation-report.md).
- [33 genuine application screenshots](docs/evidence/screenshots/README.md), captured from the running Swagger UI.
- [Team workflow](docs/team-workflow.md) and [contribution attribution](docs/contributions.md).

Services interact through HTTP APIs. Their tables share one PostgreSQL database to preserve physical foreign keys. Each service owns its writes. Users, assets, incidents, notes, history, threats, and audit logs are persisted. Audit and notification payloads are stored transactionally. Tamer's launcher delivers audit events to his Logs service when `AUDIT_URL` is configured; Joe's Notifications service now accepts authenticated, idempotent deliveries when `NOTIFICATION_URL` is configured.

## Scope and operational limits

The development server binds to localhost. Public deployment still needs deployment-specific HTTPS, secret provisioning, rate limiting, monitoring, backups, and infrastructure configuration. Shared service credentials assume a trusted local deployment. There are no refresh tokens or logout endpoint; account suspension/deletion and role changes take effect on the next identity check. Access tokens expire after 30 minutes by default. Audit delivery is verified locally; Joe's notification and vulnerability-report integrations are verified locally. Notification delivery stores in-app records; playbooks track manual response actions.

GitHub CI runs the PostgreSQL suite under UTC and Beirut database defaults for all three member branches, fix branches, and PRs. It also runs the isolated nine-service HTTP verifier. Private branch protection was unavailable on the account's current GitHub plan; follow the documented manual review workflow. Do not force-push teammate branches.

## Capture application screenshots from VS Code

The built-in ChatGPT browser is unavailable in the VS Code extension. The optional capture script uses an isolated headless instance of installed Chrome, separate from your normal browser profile:

```sh
npm install --prefix _local/browser --no-audit --no-fund playwright@1.64.1
node scripts/capture_screenshots.cjs
```

Start the three services and seed demo accounts first. On other installations, set CHROME_PATH to the Chrome executable. The script executes real Swagger requests and saves 33 PNGs, captions, and a JSON manifest under `docs/evidence/screenshots/`. Crops include Request URL and Server response; authorization curl commands and the successful-login token body are outside the captured region. These are application screenshots, not Postman desktop screenshots. Running the script creates synthetic local records.

## Reproduce the complete Sprint 1 evidence

See [the evidence run guide](docs/evidence/sprint1/README.md). The dedicated capture session creates an isolated PostgreSQL database, random local-only accounts and nine temporary localhost ports. It does not reuse development records or publish credentials. Screenshot and Newman tooling are optional local dependencies; the application itself requires only requirements.lock.txt.

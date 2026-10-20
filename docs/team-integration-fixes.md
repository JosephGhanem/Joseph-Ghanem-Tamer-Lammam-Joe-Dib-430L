# Team integration fixes — 17 October 2026

The review began at `e3f109c` on Tamer's latest branch, which includes the existing Joseph and Joe commits. The fixes are isolated on `fix/team-integration`; no teammate branch was overwritten or merged during development.

## Timestamp consistency

The original combined suite had 110 passes and five failures when PostgreSQL used Beirut timezone defaults. Newly created values serialized in UTC, but reloaded threat/audit/notification timestamps used +03:00. The instants matched, while JSON strings and replay responses differed.

Application connections now explicitly request UTC from PostgreSQL. No timestamps or other existing records are rewritten, and no schema migration is needed. Three regression checks cover UTC database round trips, identical user create/retrieve responses, and an audit event near midnight whose UTC date differs from its supplied +03:00 date.

The disposable test runner supports `TEST_DATABASE_TIMEZONE` (default Asia/Beirut) and changes only the temporary database's default. CI runs the complete suite against UTC and Asia/Beirut, making the regression visible outside the original Mac environment.

## Startup and configuration

Fresh host-PostgreSQL setup now writes both local delivery endpoints, matching the existing Docker setup. `.env.example` includes the audit URL. Existing `.env` files remain untouched; check their AUDIT_URL and NOTIFICATION_URL entries against the README before launching all services. Explicit blank URLs still mean queued-only delivery.

The main setup command now starts all nine APIs and their worker. Joseph's three-service launcher remains available separately. Architecture and ownership documentation now reflect the implemented services.

## Verification actually completed

- UTC database default: 118 tests and 10 subtests passed.
- Asia/Beirut database default: 118 tests and 10 subtests passed.
- Alembic upgrade, model drift check, downgrade, and re-upgrade passed for both temporary databases.
- Real HTTP verification: 59 checks passed across nine separate FastAPI processes on temporary ports.
- Verified incident assignment → notification, all five automatic notification types, real audit delivery, idempotent replays, stable repeated mark-read timestamps, incident/vulnerability lifecycles, ordered playbook actions, and report totals reconciled with PostgreSQL.
- Terminated the temporary Notifications service: delivery failed and stayed pending; restarting it delivered the event once, with two recorded attempts.
- Terminated temporary Users: a protected Assets request returned 503 instead of permitting access.

The verifier removes its temporary database and processes. It does not use existing development credentials or records. A sanitized execution summary is committed at `evidence/team-integration-checks.json`; local process logs remain ignored under `_local/`. The existing non-failing Starlette TestClient deprecation warning remains.

Reproduce with the project virtual environment:

```sh
python -m scripts.run_tests
TEST_DATABASE_TIMEZONE=UTC python -m scripts.run_tests
python -m scripts.check_team_integration
```

These commands require a local PostgreSQL administrator capable of creating disposable databases. For Tamer's Docker setup, `scripts.run_tamer_tests` selects that server for the suite; the live verifier also respects standard PGUSER/PGPASSWORD/PGPORT connection variables.

This fix does not merge the three team PRs, create a common final report, or change historical screenshots/results. Review the fix PR against Tamer's combined branch before final team merging.

## October 20 authentication and common-package completion

Centralized credential-free HTTP 401 auditing in shared/errors.py for every service and removed Tamer's duplicate wrapper. Failed login retains one login_failed event. Logging outages fail closed with 503. Added 27 missing/malformed/invalid-token service cases, one failed-login deduplication case and one logging-outage case. The complete suite now passes 147 tests and 10 subtests under both UTC and Beirut database defaults. The live verifier now passes 68 checks and confirms one authentication-denial event at each service boundary.

The full Postman run found that cleanup of a publicly registered account can return 409 after the asynchronous worker creates retained audit/notification references. The collection now permits 204 before reference delivery or 409 after it; successful deletion of another unreferenced user is verified separately. All 187 real Postman UI requests passed their expected status checks; Newman independently passed 187 requests and 189 assertions. The common report, real evidence and explicit permission decisions supersede the earlier individual draft handoffs.

The final team-branch CI also runs the historical database-independent IP validation example. Its shared error-handler import must not initialize database settings. The audit session factory now loads PostgreSQL helpers only when logging a protected-request denial. The standalone validation unittest command passes with no database or secret environment variables; authentication-denial and logging-outage regression checks remain in the full suite.

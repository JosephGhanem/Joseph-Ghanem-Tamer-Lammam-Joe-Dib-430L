# Tamer Lammam Sprint II evidence

The Sprint I comparison uses the `sprint1-final` tag at `fe7466f`. Test and profiling data came from disposable PostgreSQL databases. The standalone Docker demonstration used its own Compose project and persistent volume. The execution logs contain synthetic records and omit credentials.

## Build and test

Create a virtual environment at `.venv`, then run these commands from each service directory under `services/`. Use a local PostgreSQL administrator with permission to create and drop disposable databases, configured through libpq variables such as `PGUSER`, `PGPASSWORD`, and `PGPORT`. The test runner creates and removes a unique database for every run.

```sh
make clean install build package test
```

The archives are written under each service's `target/` directory. They contain service code and its runtime imports. Apply repository migrations before running a package against PostgreSQL. For full-suite coverage, run this from the repository root.

```sh
.venv/bin/python -m scripts.run_tests \
  --cov=services.threat_intelligence --cov=services.audit_logging --cov=services.security_reports \
  --cov-config=scripts/tamer_sprint2/coverage.ini --cov-report=term-missing
```

## Docker and HTTP

Set `TAMER_DB_PASSWORD`, `TAMER_JWT_SECRET`, and `TAMER_SERVICE_SECRET` in an ignored, private env file. Use URL-safe random values, such as hexadecimal values from `openssl rand -hex 32`. The runtime captures used a 3-second cache TTL, a 2-failure breaker threshold, and a 4-second cooldown via `REPORT_CACHE_TTL`, `REPORT_BREAKER_FAILURES`, and `REPORT_BREAKER_COOLDOWN`.

```sh
docker compose --env-file .env.sprint2-tamer -f compose.sprint2-tamer.yaml up -d --build
.venv/bin/python -m scripts.tamer_sprint2.verify_runtime \
  --env-file .env.sprint2-tamer --postman-env /tmp/tamer-sprint2-postman.json
```

The runtime script creates synthetic logins and an indicator, restarts test services, and writes a private Postman environment. Import the collection in `postman/Tamer-Sprint-II.postman_collection.json`. Its environment uses Docker service names for Newman inside the Compose network. For Postman on the host, use mapped localhost addresses for the normal and database-outage folders. The controlled 500 folder uses a separate fixture on the Compose network and the real service exception handlers. Run the database outage folder only with the isolated Compose PostgreSQL service stopped, then start it again.

## Profiling

Use a throwaway database whose name begins with `tamer_sprint2_profile_`. Set `DATABASE_URL`, `JWT_SECRET`, and `SERVICE_SECRET` for that database. Run the baseline migrations in a checkout of `sprint1-final`, then point `PYTHONPATH` to that checkout while executing `scripts/tamer_sprint2/profile_services.py` from the Sprint II branch. Run the script with `--seed` once and capture the baseline with `--output`. Upgrade the same database with Sprint II migrations and repeat with `PYTHONPATH` set to the Sprint II checkout.

The workload uses 60,000 threats, 60,000 audit rows, and a 15,000-row report input. It records cProfile, line profiler and memory profiler output, median uninstrumented timings, PostgreSQL's execution plan for the threat query, and returned IDs. The synthetic data distribution, process memory, and concurrent activity can affect measurements.

## Postman desktop and GitHub screenshots

The [Postman manifest](postman/manifest.json) indexes all 18 desktop captures, with six HTTP responses for each service. Each capture shows the request URL, returned status and response body. The normal cases ran against the Compose services. The 500 cases used the temporary exception fixture, and the 503 cases ran while the isolated PostgreSQL container was stopped. PostgreSQL was restarted afterward. The Word report presents the same captures with unused editor space cropped out for readability.

The [Sprint I baseline capture](github/sprint1-github-history.png) and [Sprint II branch capture](github/sprint2-github-history.png) show authenticated GitHub Commits API responses for `sprint1-final` and `sprint2-tamer`. Those requests returned the verified baseline `fe7466f` and the implementation and report commits `26a4eee` and `4897ce1` before the screenshot evidence was committed.

## Live terminal screenshots and artifacts

The [terminal screenshots](terminal/) were captured from a browser terminal emulator receiving a live pseudoterminal stream. They show the Make and PyBuilder package builds, per-service pytest runs, combined test coverage, Docker image and container checks, persistence after restarts, and all three before-and-after profiles. Each professional enhancement also has live screenshots. The breaker capture shows two HTTPX timeouts with the Threat Intelligence container paused, followed by an open circuit, a half-open probe, and recovery.

The [generated packages](packages/) contain the actual PyBuilder archives. The profiling text files contain the full CPU, line and memory outputs from the same before-and-after run shown in the screenshots.

The Alembic merge revision joins the team and Tamer migration heads. The [upgrade transcript](migration-upgrade.txt) shows a database upgraded from the team revision to the combined head. Alembic found no schema differences and PostgreSQL listed both the team and Tamer indexes.

After integration, the combined suite passed 160 pytest tests and 10 subtests. Line coverage across the three assigned services was 97%. The [nine-service HTTP verification](team-http-integration.json) passed all 68 checks, and the Postman collection passed all 42 assertions again.

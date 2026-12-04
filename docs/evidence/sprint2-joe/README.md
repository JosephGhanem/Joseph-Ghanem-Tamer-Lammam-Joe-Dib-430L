# Joe Dib Sprint II handoff

Joe owns Vulnerability Management, Notification and Alert Management, and Security Playbook and Response Automation. The implementation extends the Sprint I tag `sprint1-final` at `fe7466f` and starts from the integrated Sprint II baseline at `07ee7d7`. Review the Joe-only changes against `sprint2-tamer`.

| Service | Build and Docker | Main checks | Enhancement |
| --- | --- | --- | --- |
| Vulnerability Management | `services/vulnerabilities`, localhost port 8207 | Lifecycle, CVSS, asset dependency, permissions, filtered search | `GET /Joe-Dib/ready` checks PostgreSQL, identity and assets |
| Notifications | `services/notifications`, localhost port 8208 | Recipient ownership, first read timestamp, delivery retries, duplicate reminders | `GET /Joe-Dib/ready` checks PostgreSQL and identity. The workflow scan reminds owners of overdue critical alerts |
| Playbook Automation | `services/playbooks`, localhost port 8209 | Step ordering, lifecycle, history, recommendation boundaries | `GET /Joe-Dib/playbooks/recommendations` uses category and severity |

## Run and review

- Run `make clean install build package test` in each service directory. Set `PYTHON` to an absolute virtual-environment Python path and `PGUSER` for a local disposable PostgreSQL server. The shared test runner creates and removes separate databases. The [packages](packages/) contain the actual build archives.
- Start `docker compose --env-file .env.sprint2-joe -f compose.sprint2-joe.yaml up -d --build`. Store generated URL-safe values of at least 32 characters in the ignored environment file for `JOE_DB_PASSWORD`, `JOE_JWT_SECRET`, and `JOE_SERVICE_SECRET`. The Compose demonstration uses an isolated network and PostgreSQL volume. The fixture identity and assets services bind to localhost ports 8201 and 8202.
- Run `python -m scripts.joe_sprint2.verify_runtime --env-file .env.sprint2-joe --accounts /tmp/joe-sprint2-accounts.json` from the repository root. The script creates synthetic data and private credentials. Use a fresh lab database when reproducing the exact reminder counts.
- The workflow threshold is `JOE_OVERDUE_MINUTES` and defaults to 60. The evidence uses 5. As an administrator, call `POST /Joe-Dib/notifications/workflow-alerts/scan` for an on-demand scan. Enable the `automation` Compose profile for periodic scanning. A durable receipt and reminder share one transaction. Repeated or concurrent scans cannot create a second reminder for the same alert.
- Verify recommendations with `GET /Joe-Dib/playbooks/recommendations?category=Malware&severity=High`. Store a playbook with the same category and severity first. Matching ignores category case and surrounding whitespace, limits results, and returns an empty list when no playbook matches.
- Run the [Postman collection](../../../postman/Joe-Sprint-II.postman_collection.json) with private synthetic credentials. The controlled 500 folder mounts the isolated fault fixture, and the 503 folder runs while the Joe lab database is stopped. Restore PostgreSQL after the outage check.
- For profiling, use an empty database named `joe_sprint2_profile_*`. Upgrade it to `sprint1-final` using a separate baseline checkout. Set `PYTHONPATH` to that checkout and run the current `scripts/joe_sprint2/profile_services.py --seed` and then `--output profile-before.txt`. Upgrade the same database from Joe’s checkout and repeat the measurement with `PYTHONPATH` pointing there. The saved measurements include cProfile, line, memory, and PostgreSQL plan output.

The report puts the [live terminal captures](terminal/), [Postman desktop screenshots](postman/), and [history captures](github/) next to their explanations. Controlled errors and historical workflow age use synthetic lab fixtures.

Verification passed 164 pytest tests, 10 subtests, 42 Newman assertions and 68 live checks across the team stack. Runtime line coverage across Joe’s services and readiness module was 98%.

# Guided setup and first validation exercise (Tamer Lammam)

Historical learning milestone. For the current required service implementation, use [the implementation notes](tamer-implementation.md); the practice application and real threat service share port 8004 and must run separately.

This milestone prepares the environment and demonstrates one small input-validation example. It does not complete the required Threat Intelligence, Audit Logging, or Reports services. Tamer confirmed that implementation must remain guided. Read [the requirements plan](tamer-service-plan.md) before adding assignment endpoints.

## Environment commands

Run from the repository root. Each command has a distinct purpose:

```sh
python3 -m venv .venv
# Creates an isolated Python installation for this repository; needed once.
.venv/bin/python -m pip install -r requirements.lock.txt
# Installs the versions already recorded by Joseph.
.venv/bin/python -m scripts.setup_tamer_environment
# Creates .env with random local secrets, refusing to overwrite an existing file.
docker compose -f compose.tamer.yaml up -d --wait
# Starts a separate PostgreSQL 17 container, volume, and localhost port 55435.
.venv/bin/python -m alembic upgrade head
# Applies Joseph's existing database schema to this new database.
.venv/bin/python -m alembic check
# Checks whether the database matches the current shared SQLAlchemy models.
.venv/bin/python -m uvicorn services.threat_intelligence.practice:app --host 127.0.0.1 --port 8004
# Starts only the learning API. Ctrl+C stops it.
```

On this machine the virtual environment and local configuration may already exist; do not recreate or overwrite them. Use `docker compose -f compose.tamer.yaml stop` to stop only this project's database without deleting its records. The Docker database account is for isolated local development. No teammates' databases or running containers are reused.

Joseph's README and historical evidence describe his environment; their existence does not mean those accounts, screenshots, or results were generated on Tamer's machine. Local demo seeding is optional and not required by this example. No local password, token, or `.env` belongs in Git.

## Try the learning API

Open http://127.0.0.1:8004/Tamer-Lammam/docs. The only operation is `POST /Tamer-Lammam/practice/ip-indicators/validate`. It accepts a JSON object containing one string field, `value`, and returns the canonical IP. It does not authenticate users, write a database record, or implement `POST /threats`. Keep the server bound to localhost.

Import `postman/Tamer-Lammam-learning.postman_collection.json` into Postman. The collection uses `base_url=http://127.0.0.1:8004` and includes expected-status assertions. Its four cases are valid IPv4, canonicalized IPv6, invalid IPv4, and a missing required field. The first two should return 200; the last two should return 422. Expected outcomes are acceptance criteria, not execution evidence.

Run the example checks without touching any database:

```sh
.venv/bin/python -m unittest services.threat_intelligence.test_practice -v
```

The shared `tests/` directory has Joseph's separate disposable-database safety checks. Do not bypass them to run direct pytest against the development database.

Four real Swagger execution screenshots of this exercise are in [Tamer's learning gallery](evidence/tamer-learning/README.md). They show successful and rejected requests; they do not establish completion of the required service APIs. The gallery includes reproduction instructions.

## Understand this example before extending it

Read `services/threat_intelligence/practice.py` and explain:

1. Why `ip_address` rejects `999.1.1.1`, `example.com`, and an address with `/24`.
2. Why equivalent IPv6 spellings should produce the same stored threat value.
3. Why the actual database must enforce uniqueness on both threat type and normalized value.
4. Why validation is separate from authentication and role checks.

Then add a domain validator yourself in a separate practice model. Decide how to handle case, surrounding whitespace, trailing dots, internationalized names, URLs with paths, and empty labels. Write accepted and rejected examples first. Discuss the policy before using it in required APIs.

For file hashes, agree supported algorithms and corresponding lengths before writing validation. A hexadecimal-looking string alone does not identify an algorithm. Domain/hash rules are student exercises, not implemented features.

## Next implementation milestone

After Tamer reviews and explains the example, define the actual threat schema and a migration based on Joseph's current Alembic head. Add administrator-only creation using fresh identity checks through Joseph's API. Demonstrate successful insertion, rejected formats, duplicates, missing authentication, and an authenticated analyst being denied creation. Only then extend CRUD and search.

Before audit implementation, agree the conflicting analyst search permission. Use `X-Service-Key` and `Idempotency-Key` from Joseph's proposed outbox contract, nullable unknown actors, original event timestamps, and safe historical deletion rules. Before reports, agree Joe's vulnerability API and failure behavior.

## References and AI disclosure

- [Python ipaddress](https://docs.python.org/3/library/ipaddress.html): parsing and canonical IP representation.
- [Pydantic validators](https://docs.pydantic.dev/latest/concepts/validators/): field validation.
- [FastAPI first steps](https://fastapi.tiangolo.com/tutorial/first-steps/): application and route structure.
- [Docker Compose startup order](https://docs.docker.com/compose/how-tos/startup-order/): database readiness healthchecks.

Codex prepared this example, setup, documentation, and behavioral checks. Tamer must review and extend them; no student-authored completed backend, real Postman screenshots, or final report is claimed.

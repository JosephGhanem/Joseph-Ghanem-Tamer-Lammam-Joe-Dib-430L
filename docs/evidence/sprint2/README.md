# Sprint II evidence | Joseph Ghanem

Sprint I is recoverable at `sprint1-final` (`fe7466f`). Sprint II extends the
three existing directories for Users and Identity, Assets, and Incidents.
The team integration target is `sprint2`.

## Reproduce the results

Use Python 3.13, Postman CLI, Docker Compose, and a disposable local PostgreSQL
instance listening on 127.0.0.1. The examples use port 55438. Configure the local
server for the current macOS user and set `PGPORT` to its port.

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock.txt -r scripts/sprint2/requirements-tools.txt
export PGPORT=55438
for service in users_identity assets incidents; do
  (cd "services/$service" && make install build test clean package && tar -tzf target/*.tar.gz)
done
.venv/bin/coverage run --rcfile=scripts/sprint2/coverage.ini -m scripts.run_tests
.venv/bin/coverage combine --rcfile=scripts/sprint2/coverage.ini
.venv/bin/coverage report --rcfile=scripts/sprint2/coverage.ini -m
bash scripts/sprint2/profile_compare.sh .venv/bin/python sprint1-final
bash scripts/sprint2/run_postman.sh .venv/bin/python
python3.13 -m scripts.sprint2.generate_secrets
docker compose -f compose.sprint2.yaml build
docker compose -f compose.sprint2.yaml up -d
bash scripts/sprint2/verify_docker.sh
```

Make installs pinned application dependencies, compiles service and shared
sources through PyBuilder, runs service-focused pytest cases, removes build
output, and creates a source archive. The archived dependency lock and Python
package paths are listed in each build transcript. The regression runner
migrates, tests, downgrades, and removes its unique test database.

## Evidence files

- `build-*.txt` records all five Make targets and archive contents.
- `pytest.txt` and `coverage.txt` record the full regression and branch coverage.
- `docker-build.txt` and `docker-runtime.txt` show images, network, mapped ports,
  logs, container restarts and a persisted registration.
- `before/` and `after/` contain cProfile, line_profiler, memory_profiler
  and PostgreSQL query plans. The repeated workload calls route functions
  directly against PostgreSQL and includes response model validation for rows.
- `postman.txt` records actual HTTP requests and JSON errors. The local
  Postman harness injects controlled 500 and 503 failures into the database
  dependency on loopback ports 8301–8303. The Docker deployment uses the normal
  apps. Malformed JSON returns 400. Field validation retains 422 and state
  conflicts retain 409.
- For direct screenshots, capture the terminal immediately after each command
  and any generated output listing. In Postman Desktop import the collection,
  set `labPassword` for the live disposable lab, and capture the request
  and response for each status. Use `Joseph Ghanem | <service> | <requirement>
  | <operation>` as each caption and redact credentials and authorization
  headers before sharing.

## Local configuration and credential replacement

Sprint I used environment variables and a local dotenv file. Sprint II also
loads Compose-mounted files from `/run/secrets`. Environment values and dotenv
values take priority. Missing or short signing keys and example key values
fail validation. The generator creates ignored files under a private parent
directory and refuses to run over an existing directory. Deploy the stack
with generated keys and keep passwords, signing keys and tokens out of logs
and screenshots.

For JWT rotation, replace `_local/sprint2-secrets/jwt_secret` with a new random
value and recreate all JWT issuers and validators together. Existing bearer
tokens expire immediately after the change. For service key rotation, replace
`service_secret` and recreate the calling and receiving services together.
For a PostgreSQL password change, stop application traffic, change the
`joseph` database role password using PostgreSQL's interactive `\\password`,
update both `postgres_password` and `database_url` in the secret directory,
and recreate the stack while retaining the data volume. Verify health and
log in with a fresh token after replacement. Updating the Compose secret
file alone does not change an initialized PostgreSQL role password.

Authentication limits use per-IP, per-route fixed windows. Set
`AUTH_RATE_LIMIT` and `AUTH_RATE_WINDOW_SECONDS` before starting the service.
The identity image uses one worker and ignores forwarded IP headers. In a
multi-worker deployment, use a shared atomic limiter.

## Verified JWT replacement

With the isolated Compose stack already running, execute:

```sh
.venv/bin/python -m scripts.sprint2.verify_rotation
```

The script registers a synthetic account, records successful bearer access
before rotation, atomically replaces the mounted JWT key, recreates the three
application containers and checks the original and newly issued tokens.
The original bearer returned 401 and the replacement bearer returned 200
from Users and Identity and Incident Management. Signing keys and bearer
values are omitted from `rotation.txt`. This demonstration rotates the JWT
key. The service-key and PostgreSQL password procedures are documented above.

The updated Word report embeds direct macOS Terminal captures for all three
services. The history captures show the verified responses from GitHub's
authenticated REST API for the `sprint1-final` tag and the `sprint2` branch.
The HTTP captures show Postman CLI requests, response statuses and bodies
from the running services, plus the live repeat-run assertion summary.

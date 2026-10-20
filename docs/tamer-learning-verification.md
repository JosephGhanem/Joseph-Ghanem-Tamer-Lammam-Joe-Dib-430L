# Learning milestone verification (Tamer Lammam)

Historical evidence for the early exercise. Current verification is in [the implementation notes](tamer-implementation.md) and [runtime evidence](evidence/tamer-runtime.json).

Verified on October 16, 2026, in Tamer's local workspace. These results cover setup and the IP-validation teaching example. They do not demonstrate completed assignment APIs or establish student understanding.

## Actual results

| Check | Observed result |
| --- | --- |
| GitHub account API | Authenticated as `tamlam10`; repository push permission true |
| Dependency consistency | `python -m pip check`: no broken requirements |
| Isolated PostgreSQL | Container `tamer-435-learning-postgres-1` healthy; database `tamer_435_sprint1` on localhost port 55435 |
| Existing migration | `python -m alembic upgrade head` succeeded; revision `2bb43dc99c8d` queried from the database |
| Model/schema comparison | `python -m alembic check`: no new upgrade operations detected |
| IP practice checks | `python -m unittest services.threat_intelligence.test_practice -v`: 2 tests passed, covering valid/canonicalized addresses and eight invalid-input cases |
| Shared regression suite | Joseph's `scripts.run_tests`, pointed at the isolated Docker server through private PG environment variables: 36 passed, 10 subtests passed; disposable test database removed by the runner |
| Real HTTP / Postman collection | Postman's Newman Docker runner: 4 requests and 8 assertions passed, 0 failures |
| Real browser execution / screenshots | Four Swagger UI requests executed in isolated Chrome: two HTTP 200 and two HTTP 422; real screenshots and response manifest in [the learning gallery](evidence/tamer-learning/README.md) |

Newman executed the exported `postman/Tamer-Lammam-learning.postman_collection.json` against the live practice server. The Docker runner used `base_url=http://host.docker.internal:8004` to reach the host; Postman desktop uses the collection's default `http://127.0.0.1:8004`.

| Real practice request | Actual HTTP status | Actual returned value / error |
| --- | --- | --- |
| IPv4 `192.0.2.10` | 200 | `192.0.2.10` |
| Expanded IPv6 `2001:0db8:0000:0000:0000:0000:0000:0001` | 200 | `2001:db8::1` |
| Invalid IPv4 `999.1.1.1` | 422 | `status: error`, `message: Request validation failed` |
| Missing `value` | 422 | `status: error`, `message: Request validation failed` |

Reproduce the collection run with Docker Desktop and the practice API running:

```sh
docker run --rm \
  --mount "type=bind,source=$PWD/postman,target=/etc/newman,readonly" \
  postman/newman:alpine run Tamer-Lammam-learning.postman_collection.json \
  --env-var base_url=http://host.docker.internal:8004
```

The runner image resolved to digest `sha256:d9b5e780ead0026bbb37f3759cd7b10fc8a88cd4030c8266a7c5e343d75a5198` for this run. The image tag can move; this is a record of the actual run.

## Scope and limitations

- No required threat CRUD/search, audit storage, or reporting APIs have been implemented in this milestone.
- Authentication, roles, automatic audit ingestion, immutable log storage, and report aggregation remain future guided milestones.
- The database contains Joseph's base schema; Tamer's Threats and Logs migrations are not created yet. No required service sample records are claimed.
- Four real Swagger application screenshots of the learning example are captured in [Tamer's gallery](evidence/tamer-learning/README.md). They are not Postman desktop screenshots or evidence of completed assignment services. Existing Joseph screenshots retain their original provenance.
- The regression suite emitted one upstream Starlette TestClient deprecation warning about `httpx`; tests passed. Joseph's dependency lock was preserved.
- Browser interaction was automated with Playwright and installed Chrome, using a fresh isolated profile. The capture script submits actual JSON in Swagger, verifies the live response status and body, and saves unmodified screenshot pixels. Captions identify Tamer and the API purpose; no private accounts, passwords, or tokens are used. Reproduce with `python -m scripts.capture_tamer_practice` after installing its optional tooling.
- Local `.env`, generated secrets, virtual environment, and Docker database contents are excluded from Git.

AI assistance: Codex prepared and executed this learning milestone. Tamer selected the service allocation and guided mode. These checks do not claim that Tamer independently authored or demonstrated the required services.

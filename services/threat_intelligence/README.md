# Service 4: Threat Intelligence

Owner: Tamer Lammam.

Six protected CRUD/search APIs are implemented in `main.py`, with PostgreSQL uniqueness and type-specific validation. This AI-assisted draft requires student review/adaptation; see [implementation notes](../../docs/tamer-implementation.md) and [API reference](../../docs/tamer-api-reference.md).

Run from the repository root:

```sh
.venv/bin/python -m uvicorn services.threat_intelligence.main:app --host 127.0.0.1 --port 8004
```

Open http://127.0.0.1:8004/Tamer-Lammam/docs. Use `scripts.run_tamer_services` to start identity dependencies and audit delivery too. The earlier `practice.py` remains an isolated teaching example; run it separately, since it uses the same port.

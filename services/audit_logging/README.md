# Service 5: Audit Logging

Owner: Tamer Lammam.

Six protected APIs are implemented in `main.py`. PostgreSQL rejects log updates; durable retry receipts prevent duplicate or resurrected records. The local launcher delivers real transactional outbox events. This AI-assisted draft requires student review/adaptation.

See [implementation and access rules](../../docs/tamer-implementation.md), [API reference](../../docs/tamer-api-reference.md), and [real runtime verification](../../docs/evidence/tamer-runtime.json). Swagger: http://127.0.0.1:8005/Tamer-Lammam/docs. Set `AUDIT_URL=http://127.0.0.1:8005/Tamer-Lammam/logs` in private `.env` and run `.venv/bin/python -m scripts.run_tamer_services`.

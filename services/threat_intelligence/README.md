# Service 4: Threat Intelligence

Owner: Tamer Lammam.

Required CRUD/search APIs are pending guided implementation. A separate IP-validation practice API is available; it does not store threats or implement the assignment's protected APIs.

Run from the repository root:

```sh
.venv/bin/python -m uvicorn services.threat_intelligence.practice:app --host 127.0.0.1 --port 8004
```

Open http://127.0.0.1:8004/Tamer-Lammam/docs and follow [the learning milestone](../../docs/tamer-learning-milestone.md) and [requirements guide](../../docs/tamer-service-plan.md).

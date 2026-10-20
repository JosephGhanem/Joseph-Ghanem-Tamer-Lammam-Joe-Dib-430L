# Real learning-example screenshots (Tamer Lammam)

These images show actual requests executed through the local FastAPI Swagger UI. They are application screenshots, not Postman desktop screenshots. They document the AI-assisted IP-validation exercise only; they do not prove completion of Threat Intelligence, Audit Logging, or Security Reports. No image pixels or response text were fabricated or altered.

Each capture includes the submitted JSON, request URL, and live server response. The manifest records actual requests, responses, status codes, and capture times. No passwords or tokens are used by this learning endpoint.

Reproduce with the practice server running:

```sh
.venv/bin/python -m pip install --target _local/browser-python playwright
.venv/bin/python -m scripts.capture_tamer_practice
```

## Tamer Lammam — Validate a valid IPv4 indicator

`POST /Tamer-Lammam/practice/ip-indicators/validate` — HTTP 200.

![Tamer Lammam — Validate a valid IPv4 indicator](Tamer-Lammam-valid-ipv4.png)

## Tamer Lammam — Normalize a valid IPv6 indicator

`POST /Tamer-Lammam/practice/ip-indicators/validate` — HTTP 200.

![Tamer Lammam — Normalize a valid IPv6 indicator](Tamer-Lammam-canonical-ipv6.png)

## Tamer Lammam — Reject an invalid IPv4 indicator

`POST /Tamer-Lammam/practice/ip-indicators/validate` — HTTP 422.

![Tamer Lammam — Reject an invalid IPv4 indicator](Tamer-Lammam-invalid-ipv4.png)

## Tamer Lammam — Reject a missing required value

`POST /Tamer-Lammam/practice/ip-indicators/validate` — HTTP 422.

![Tamer Lammam — Reject a missing required value](Tamer-Lammam-missing-value.png)

# Actual service execution screenshots (Tamer Lammam)

Real local Swagger executions, captured in isolated Chrome. These are application screenshots, not Postman desktop screenshots. Bearer tokens stay outside the response crops; request bodies have separate unmodified captures. The vulnerability report capture deliberately shows its actual 503 error because Joe’s source is not available. The successful vulnerability response is not claimed.

Reproduce with `.venv/bin/python -m scripts.capture_tamer_services` after starting services and installing the optional Playwright tooling described in the learning gallery.

## Tamer Lammam — Create threat

`POST /Tamer-Lammam/threats` — admin; HTTP 201.

![Tamer Lammam — Create threat — request](01-create-threat-request.png)

![Tamer Lammam — Create threat — actual server response](01-create-threat-response.png)

## Tamer Lammam — List threats

`GET /Tamer-Lammam/threats` — admin; HTTP 200.

![Tamer Lammam — List threats — actual server response](02-list-threats-response.png)

## Tamer Lammam — Retrieve threat

`GET /Tamer-Lammam/threats/{threat_id}` — admin; HTTP 200.

![Tamer Lammam — Retrieve threat — actual server response](03-retrieve-threat-response.png)

## Tamer Lammam — Search threats

`GET /Tamer-Lammam/threats/search` — admin; HTTP 200.

![Tamer Lammam — Search threats — actual server response](04-search-threats-response.png)

## Tamer Lammam — Update threat

`PUT /Tamer-Lammam/threats/{threat_id}` — admin; HTTP 200.

![Tamer Lammam — Update threat — request](05-update-threat-request.png)

![Tamer Lammam — Update threat — actual server response](05-update-threat-response.png)

## Tamer Lammam — Reject duplicate indicator

`POST /Tamer-Lammam/threats` — admin; HTTP 409.

![Tamer Lammam — Reject duplicate indicator — request](06-reject-duplicate-indicator-request.png)

![Tamer Lammam — Reject duplicate indicator — actual server response](06-reject-duplicate-indicator-response.png)

## Tamer Lammam — Reject invalid IP

`POST /Tamer-Lammam/threats` — admin; HTTP 422.

![Tamer Lammam — Reject invalid IP — request](07-reject-invalid-ip-request.png)

![Tamer Lammam — Reject invalid IP — actual server response](07-reject-invalid-ip-response.png)

## Tamer Lammam — Reject analyst threat deletion

`DELETE /Tamer-Lammam/threats/{threat_id}` — analyst; HTTP 403.

![Tamer Lammam — Reject analyst threat deletion — actual server response](08-reject-analyst-threat-deletion-response.png)

## Tamer Lammam — Delete threat

`DELETE /Tamer-Lammam/threats/{threat_id}` — admin; HTTP 204.

![Tamer Lammam — Delete threat — actual server response](09-delete-threat-response.png)

## Tamer Lammam — Create audit record

`POST /Tamer-Lammam/logs` — admin; HTTP 201.

![Tamer Lammam — Create audit record — request](10-create-audit-record-request.png)

![Tamer Lammam — Create audit record — actual server response](10-create-audit-record-response.png)

## Tamer Lammam — List audit logs

`GET /Tamer-Lammam/logs` — auditor; HTTP 200.

![Tamer Lammam — List audit logs — actual server response](11-list-audit-logs-response.png)

## Tamer Lammam — Retrieve audit record

`GET /Tamer-Lammam/logs/{log_id}` — admin; HTTP 200.

![Tamer Lammam — Retrieve audit record — actual server response](12-retrieve-audit-record-response.png)

## Tamer Lammam — Search audit logs

`GET /Tamer-Lammam/logs/search` — admin; HTTP 200.

![Tamer Lammam — Search audit logs — actual server response](13-search-audit-logs-response.png)

## Tamer Lammam — Retrieve logs by user

`GET /Tamer-Lammam/logs/user/{user_id}` — admin; HTTP 200.

![Tamer Lammam — Retrieve logs by user — actual server response](14-retrieve-logs-by-user-response.png)

## Tamer Lammam — Automatic failed login logs

`GET /Tamer-Lammam/logs/search` — admin; HTTP 200.

![Tamer Lammam — Automatic failed login logs — actual server response](15-automatic-failed-login-logs-response.png)

## Tamer Lammam — Automatic permission violation logs

`GET /Tamer-Lammam/logs/search` — admin; HTTP 200.

![Tamer Lammam — Automatic permission violation logs — actual server response](16-automatic-permission-violation-logs-response.png)

## Tamer Lammam — Reject analyst log deletion

`DELETE /Tamer-Lammam/logs/{log_id}` — analyst; HTTP 403.

![Tamer Lammam — Reject analyst log deletion — actual server response](17-reject-analyst-log-deletion-response.png)

## Tamer Lammam — Delete audit record

`DELETE /Tamer-Lammam/logs/{log_id}` — admin; HTTP 204.

![Tamer Lammam — Delete audit record — actual server response](18-delete-audit-record-response.png)

## Tamer Lammam — Generate summary report

`GET /Tamer-Lammam/reports/summary` — auditor; HTTP 200.

![Tamer Lammam — Generate summary report — actual server response](19-generate-summary-report-response.png)

## Tamer Lammam — Generate incidents report

`GET /Tamer-Lammam/reports/incidents` — auditor; HTTP 200.

![Tamer Lammam — Generate incidents report — actual server response](20-generate-incidents-report-response.png)

## Tamer Lammam — Generate assets report

`GET /Tamer-Lammam/reports/assets` — auditor; HTTP 200.

![Tamer Lammam — Generate assets report — actual server response](21-generate-assets-report-response.png)

## Tamer Lammam — Generate threats report

`GET /Tamer-Lammam/reports/threats` — auditor; HTTP 200.

![Tamer Lammam — Generate threats report — actual server response](22-generate-threats-report-response.png)

## Tamer Lammam — Generate activity report

`GET /Tamer-Lammam/reports/activity` — auditor; HTTP 200.

![Tamer Lammam — Generate activity report — actual server response](23-generate-activity-report-response.png)

## Tamer Lammam — Vulnerability source unavailable

`GET /Tamer-Lammam/reports/vulnerabilities` — auditor; HTTP 503.

![Tamer Lammam — Vulnerability source unavailable — actual server response](24-vulnerability-source-unavailable-response.png)

## Tamer Lammam — Reject analyst report access

`GET /Tamer-Lammam/reports/summary` — analyst; HTTP 403.

![Tamer Lammam — Reject analyst report access — actual server response](25-reject-analyst-report-access-response.png)

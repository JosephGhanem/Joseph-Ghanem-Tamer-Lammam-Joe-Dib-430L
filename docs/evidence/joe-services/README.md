# Actual execution screenshots (Joe Dib)

Unmodified crops from real Swagger UI operations on the local PostgreSQL-backed system. These are Swagger screenshots, not Postman desktop screenshots. Every caption names Joe Dib and the API purpose. Synthetic input data was sent to actual running APIs. Login succeeds privately; successful login bodies are excluded because they contain bearer credentials. The failed-login capture shows the real error. See the manifest for timestamps, request bodies, and responses.

Reproduce: start the backend, prepare the private Postman environment, then run `.venv/bin/python -m scripts.capture_joe_services`. Requires the optional Playwright installation under `_local/browser-python` and installed Chrome.

## Joe Dib — Reject incorrect password

`POST /Joseph-Ghanem/users/login` — HTTP 401.

![Joe Dib — Reject incorrect password — request](01-reject-incorrect-password-request.png)

![Joe Dib — Reject incorrect password — actual response](01-reject-incorrect-password-response.png)

## Joe Dib — Create vulnerability

`POST /Joe-Dib/vulnerabilities` — HTTP 201.

![Joe Dib — Create vulnerability — request](02-create-vulnerability-request.png)

![Joe Dib — Create vulnerability — actual response](02-create-vulnerability-response.png)

## Joe Dib — Create second vulnerability

`POST /Joe-Dib/vulnerabilities` — HTTP 201.

![Joe Dib — Create second vulnerability — request](03-create-second-vulnerability-request.png)

![Joe Dib — Create second vulnerability — actual response](03-create-second-vulnerability-response.png)

## Joe Dib — List vulnerabilities

`GET /Joe-Dib/vulnerabilities` — HTTP 200.

![Joe Dib — List vulnerabilities — actual response](04-list-vulnerabilities-response.png)

## Joe Dib — Retrieve vulnerability

`GET /Joe-Dib/vulnerabilities/{vulnerability_id}` — HTTP 200.

![Joe Dib — Retrieve vulnerability — actual response](05-retrieve-vulnerability-response.png)

## Joe Dib — Search by CVE

`GET /Joe-Dib/vulnerabilities/search` — HTTP 200.

![Joe Dib — Search by CVE — actual response](06-search-by-cve-response.png)

## Joe Dib — Search by severity and asset

`GET /Joe-Dib/vulnerabilities/search` — HTTP 200.

![Joe Dib — Search by severity and asset — actual response](07-search-by-severity-and-asset-response.png)

## Joe Dib — Search open vulnerabilities

`GET /Joe-Dib/vulnerabilities/search` — HTTP 200.

![Joe Dib — Search open vulnerabilities — actual response](08-search-open-vulnerabilities-response.png)

## Joe Dib — Missing vulnerability

`GET /Joe-Dib/vulnerabilities/{vulnerability_id}` — HTTP 404.

![Joe Dib — Missing vulnerability — actual response](09-missing-vulnerability-response.png)

## Joe Dib — Reject employee vulnerability access

`GET /Joe-Dib/vulnerabilities` — HTTP 403.

![Joe Dib — Reject employee vulnerability access — actual response](10-reject-employee-vulnerability-access-response.png)

## Joe Dib — Reject unauthenticated access

`GET /Joe-Dib/vulnerabilities` — HTTP 401.

![Joe Dib — Reject unauthenticated access — actual response](11-reject-unauthenticated-access-response.png)

## Joe Dib — Reject CVSS outside range

`POST /Joe-Dib/vulnerabilities` — HTTP 422.

![Joe Dib — Reject CVSS outside range — request](12-reject-cvss-outside-range-request.png)

![Joe Dib — Reject CVSS outside range — actual response](12-reject-cvss-outside-range-response.png)

## Joe Dib — Reject skipped vulnerability transition

`PUT /Joe-Dib/vulnerabilities/{vulnerability_id}` — HTTP 409.

![Joe Dib — Reject skipped vulnerability transition — request](13-reject-skipped-vulnerability-transition-request.png)

![Joe Dib — Reject skipped vulnerability transition — actual response](13-reject-skipped-vulnerability-transition-response.png)

## Joe Dib — Update vulnerability details

`PUT /Joe-Dib/vulnerabilities/{vulnerability_id}` — HTTP 200.

![Joe Dib — Update vulnerability details — request](14-update-vulnerability-details-request.png)

![Joe Dib — Update vulnerability details — actual response](14-update-vulnerability-details-response.png)

## Joe Dib — Advance vulnerability to Under Investigation

`PUT /Joe-Dib/vulnerabilities/{vulnerability_id}` — HTTP 200.

![Joe Dib — Advance vulnerability to Under Investigation — request](15-advance-vulnerability-to-under-investigation-request.png)

![Joe Dib — Advance vulnerability to Under Investigation — actual response](15-advance-vulnerability-to-under-investigation-response.png)

## Joe Dib — Advance vulnerability to In Progress

`PUT /Joe-Dib/vulnerabilities/{vulnerability_id}` — HTTP 200.

![Joe Dib — Advance vulnerability to In Progress — request](16-advance-vulnerability-to-in-progress-request.png)

![Joe Dib — Advance vulnerability to In Progress — actual response](16-advance-vulnerability-to-in-progress-response.png)

## Joe Dib — Advance vulnerability to Resolved

`PUT /Joe-Dib/vulnerabilities/{vulnerability_id}` — HTTP 200.

![Joe Dib — Advance vulnerability to Resolved — request](17-advance-vulnerability-to-resolved-request.png)

![Joe Dib — Advance vulnerability to Resolved — actual response](17-advance-vulnerability-to-resolved-response.png)

## Joe Dib — Advance vulnerability to Closed

`PUT /Joe-Dib/vulnerabilities/{vulnerability_id}` — HTTP 200.

![Joe Dib — Advance vulnerability to Closed — request](18-advance-vulnerability-to-closed-request.png)

![Joe Dib — Advance vulnerability to Closed — actual response](18-advance-vulnerability-to-closed-response.png)

## Joe Dib — Reject analyst vulnerability deletion

`DELETE /Joe-Dib/vulnerabilities/{vulnerability_id}` — HTTP 403.

![Joe Dib — Reject analyst vulnerability deletion — actual response](19-reject-analyst-vulnerability-deletion-response.png)

## Joe Dib — Delete second vulnerability

`DELETE /Joe-Dib/vulnerabilities/{vulnerability_id}` — HTTP 204.

![Joe Dib — Delete second vulnerability — actual response](20-delete-second-vulnerability-response.png)

## Joe Dib — Create Security Alert

`POST /Joe-Dib/notifications` — HTTP 201.

![Joe Dib — Create Security Alert — request](21-create-security-alert-request.png)

![Joe Dib — Create Security Alert — actual response](21-create-security-alert-response.png)

## Joe Dib — Create System Notification

`POST /Joe-Dib/notifications` — HTTP 201.

![Joe Dib — Create System Notification — request](22-create-system-notification-request.png)

![Joe Dib — Create System Notification — actual response](22-create-system-notification-response.png)

## Joe Dib — Create Threat Alert

`POST /Joe-Dib/notifications` — HTTP 201.

![Joe Dib — Create Threat Alert — request](23-create-threat-alert-request.png)

![Joe Dib — Create Threat Alert — actual response](23-create-threat-alert-response.png)

## Joe Dib — Create Vulnerability Alert

`POST /Joe-Dib/notifications` — HTTP 201.

![Joe Dib — Create Vulnerability Alert — request](24-create-vulnerability-alert-request.png)

![Joe Dib — Create Vulnerability Alert — actual response](24-create-vulnerability-alert-response.png)

## Joe Dib — Create Incident Assignment

`POST /Joe-Dib/notifications` — HTTP 201.

![Joe Dib — Create Incident Assignment — request](25-create-incident-assignment-request.png)

![Joe Dib — Create Incident Assignment — actual response](25-create-incident-assignment-response.png)

## Joe Dib — Retrieve user notifications

`GET /Joe-Dib/notifications/user/{user_id}` — HTTP 200.

![Joe Dib — Retrieve user notifications — actual response](26-retrieve-user-notifications-response.png)

## Joe Dib — Retrieve notification

`GET /Joe-Dib/notifications/{notification_id}` — HTTP 200.

![Joe Dib — Retrieve notification — actual response](27-retrieve-notification-response.png)

## Joe Dib — Missing notification

`GET /Joe-Dib/notifications/{notification_id}` — HTTP 404.

![Joe Dib — Missing notification — actual response](28-missing-notification-response.png)

## Joe Dib — Mark notification read

`PUT /Joe-Dib/notifications/{notification_id}/read` — HTTP 200.

![Joe Dib — Mark notification read — actual response](29-mark-notification-read-response.png)

## Joe Dib — Repeat mark-read preserves timestamp

`PUT /Joe-Dib/notifications/{notification_id}/read` — HTTP 200.

![Joe Dib — Repeat mark-read preserves timestamp — actual response](30-repeat-mark-read-preserves-timestamp-response.png)

## Joe Dib — Search read notifications

`GET /Joe-Dib/notifications/search` — HTTP 200.

![Joe Dib — Search read notifications — actual response](31-search-read-notifications-response.png)

## Joe Dib — Search type and severity

`GET /Joe-Dib/notifications/search` — HTTP 200.

![Joe Dib — Search type and severity — actual response](32-search-type-and-severity-response.png)

## Joe Dib — Search user

`GET /Joe-Dib/notifications/search` — HTTP 200.

![Joe Dib — Search user — actual response](33-search-user-response.png)

## Joe Dib — Reject another user’s notification access

`GET /Joe-Dib/notifications/{notification_id}` — HTTP 403.

![Joe Dib — Reject another user’s notification access — actual response](34-reject-another-user-s-notification-access-response.png)

## Joe Dib — Reject auditor mark-read

`PUT /Joe-Dib/notifications/{notification_id}/read` — HTTP 403.

![Joe Dib — Reject auditor mark-read — actual response](35-reject-auditor-mark-read-response.png)

## Joe Dib — Reject employee search

`GET /Joe-Dib/notifications/search` — HTTP 403.

![Joe Dib — Reject employee search — actual response](36-reject-employee-search-response.png)

## Joe Dib — Reject employee notification deletion

`DELETE /Joe-Dib/notifications/{notification_id}` — HTTP 403.

![Joe Dib — Reject employee notification deletion — actual response](37-reject-employee-notification-deletion-response.png)

## Joe Dib — Delete notification

`DELETE /Joe-Dib/notifications/{notification_id}` — HTTP 204.

![Joe Dib — Delete notification — actual response](38-delete-notification-response.png)

## Joe Dib — Create playbook

`POST /Joe-Dib/playbooks` — HTTP 201.

![Joe Dib — Create playbook — request](39-create-playbook-request.png)

![Joe Dib — Create playbook — actual response](39-create-playbook-response.png)

## Joe Dib — Create second playbook

`POST /Joe-Dib/playbooks` — HTTP 201.

![Joe Dib — Create second playbook — request](40-create-second-playbook-request.png)

![Joe Dib — Create second playbook — actual response](40-create-second-playbook-response.png)

## Joe Dib — List playbooks

`GET /Joe-Dib/playbooks` — HTTP 200.

![Joe Dib — List playbooks — actual response](41-list-playbooks-response.png)

## Joe Dib — Missing playbook

`GET /Joe-Dib/playbooks/{playbook_id}` — HTTP 404.

![Joe Dib — Missing playbook — actual response](42-missing-playbook-response.png)

## Joe Dib — Add response step 1

`POST /Joe-Dib/playbooks/{playbook_id}/actions` — HTTP 201.

![Joe Dib — Add response step 1 — request](43-add-response-step-1-request.png)

![Joe Dib — Add response step 1 — actual response](43-add-response-step-1-response.png)

## Joe Dib — Add response step 2

`POST /Joe-Dib/playbooks/{playbook_id}/actions` — HTTP 201.

![Joe Dib — Add response step 2 — request](44-add-response-step-2-request.png)

![Joe Dib — Add response step 2 — actual response](44-add-response-step-2-response.png)

## Joe Dib — Reject duplicate action step

`POST /Joe-Dib/playbooks/{playbook_id}/actions` — HTTP 409.

![Joe Dib — Reject duplicate action step — request](45-reject-duplicate-action-step-request.png)

![Joe Dib — Reject duplicate action step — actual response](45-reject-duplicate-action-step-response.png)

## Joe Dib — Reject out-of-order execution

`PUT /Joe-Dib/actions/{action_id}/status` — HTTP 409.

![Joe Dib — Reject out-of-order execution — request](46-reject-out-of-order-execution-request.png)

![Joe Dib — Reject out-of-order execution — actual response](46-reject-out-of-order-execution-response.png)

## Joe Dib — Reject skipped action lifecycle

`PUT /Joe-Dib/actions/{action_id}/status` — HTTP 409.

![Joe Dib — Reject skipped action lifecycle — request](47-reject-skipped-action-lifecycle-request.png)

![Joe Dib — Reject skipped action lifecycle — actual response](47-reject-skipped-action-lifecycle-response.png)

## Joe Dib — Step 1 In Progress

`PUT /Joe-Dib/actions/{action_id}/status` — HTTP 200.

![Joe Dib — Step 1 In Progress — request](48-step-1-in-progress-request.png)

![Joe Dib — Step 1 In Progress — actual response](48-step-1-in-progress-response.png)

## Joe Dib — Step 1 Completed

`PUT /Joe-Dib/actions/{action_id}/status` — HTTP 200.

![Joe Dib — Step 1 Completed — request](49-step-1-completed-request.png)

![Joe Dib — Step 1 Completed — actual response](49-step-1-completed-response.png)

## Joe Dib — Step 2 In Progress

`PUT /Joe-Dib/actions/{action_id}/status` — HTTP 200.

![Joe Dib — Step 2 In Progress — request](50-step-2-in-progress-request.png)

![Joe Dib — Step 2 In Progress — actual response](50-step-2-in-progress-response.png)

## Joe Dib — Step 2 Completed

`PUT /Joe-Dib/actions/{action_id}/status` — HTTP 200.

![Joe Dib — Step 2 Completed — request](51-step-2-completed-request.png)

![Joe Dib — Step 2 Completed — actual response](51-step-2-completed-response.png)

## Joe Dib — Retrieve playbook with history

`GET /Joe-Dib/playbooks/{playbook_id}` — HTTP 200.

![Joe Dib — Retrieve playbook with history — actual response](52-retrieve-playbook-with-history-response.png)

## Joe Dib — Reject employee playbook access

`GET /Joe-Dib/playbooks` — HTTP 403.

![Joe Dib — Reject employee playbook access — actual response](53-reject-employee-playbook-access-response.png)

## Joe Dib — Reject analyst playbook deletion

`DELETE /Joe-Dib/playbooks/{playbook_id}` — HTTP 403.

![Joe Dib — Reject analyst playbook deletion — actual response](54-reject-analyst-playbook-deletion-response.png)

## Joe Dib — Delete second playbook

`DELETE /Joe-Dib/playbooks/{playbook_id}` — HTTP 204.

![Joe Dib — Delete second playbook — actual response](55-delete-second-playbook-response.png)

## Joe Dib — Generate integrated vulnerability report

`GET /Tamer-Lammam/reports/vulnerabilities` — HTTP 200.

![Joe Dib — Generate integrated vulnerability report — actual response](56-generate-integrated-vulnerability-report-response.png)

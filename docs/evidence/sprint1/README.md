# Sprint 1 — actual team execution evidence

Captured on 20 October 2026 from the running personal project. All records are synthetic. This is the current shared evidence set; earlier Swagger/draft artifacts remain historical.

- **Postman desktop:** 187 real UI executions, all expected status checks passed. The signed-out lightweight client sent every request through its normal controls. Each request/response pair is an unmodified panel crop; credential bodies/headers and successful-login token bodies are excluded. Long responses show the visible viewport.
- **Newman:** 187 requests, 189 assertions, zero failures across the three collections. See [safe summary](newman-summary.json).
- **PostgreSQL:** actual schema, PK/FK metadata, stored sample rows and before/after SELECT snapshots. [Raw snapshots](database-snapshots.json) were captured around the UI run, before the independent Newman replay. The [database viewer images](database/) are explicitly labeled SQL-result viewers, not pgAdmin or Postman.
- **GitHub:** [native Chrome views of authenticated GitHub API responses](github/) and actual commit metadata for all three members; no authentication token is shared. These precede final integration merges.
- **Report:** [common Word report](../../Sprint-1-Common-Team-Report.docx), with all 54 required routes documented and actual API/database figures embedded.

## Reproduce

Use a local PostgreSQL account that may create disposable databases and the project Python environment. Start `python -m scripts.sprint1_evidence_session`; it generates private `_local/sprint1-session.json`, starts nine APIs on temporary ports, and cleans its processes/database when stopped. The development database is untouched.

Install optional capture tools with `npm install --prefix _local/evidence-tools --no-audit --no-fund playwright newman`. Start Postman with an isolated `--user-data-dir` inside `_local/postman-profile` and remote debugging enabled; select **Continue without an account → Open Lightweight API Client**. The app records its actual debugging port in the profile's `DevToolsActivePort`. On macOS, unset `ELECTRON_RUN_AS_NODE` when launching the desktop app.

Run `node scripts/capture_sprint1_postman.cjs` with `EVIDENCE_PYTHON` pointing to the project Python if it is not `.venv/bin/python`. The script supports resuming the same session through an ignored private state file. Archive the existing evidence and remove the ignored `_local/sprint1-ui-state.json` before starting a new capture session; do not combine snapshots from separate databases.

Run `node scripts/run_sprint1_newman.cjs`, `python -m scripts.export_team_schema`, and `node scripts/capture_sprint1_database.cjs`. Use the installed Chrome executable or adjust the capture script for your OS. `node scripts/capture_sprint1_github.cjs` requires authenticated `gh` (or `GH_PATH`) and captures the documented representative commits. No GitHub credentials appear in output images.

Build the Word report with `python scripts/build_sprint1_report.py` in an environment containing python-docx and Pillow, then render and review it before sharing. The builder requires the complete actual evidence set; it does not generate mock API output.

After capture, stop only the dedicated evidence session or remove its ignored ready file. Generated session credentials remain private and become unusable when its disposable database is removed. The Postman evidence profile contains those disposable credentials; do not share that profile.

## All actual Postman cases

### Joseph Ghanem — Register public employee

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/register` — actual HTTP 201.

![Joseph Ghanem — Register public employee — actual request](postman/001-joseph-ghanem-register-public-employee-request.png)

![Joseph Ghanem — Register public employee — actual response](postman/001-joseph-ghanem-register-public-employee-response.png)

### Joseph Ghanem — Reject duplicate username

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/register` — actual HTTP 409.

![Joseph Ghanem — Reject duplicate username — actual request](postman/002-joseph-ghanem-reject-duplicate-username-request.png)

![Joseph Ghanem — Reject duplicate username — actual response](postman/002-joseph-ghanem-reject-duplicate-username-response.png)

### Joseph Ghanem — Reject invalid email

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/register` — actual HTTP 422.

![Joseph Ghanem — Reject invalid email — actual request](postman/003-joseph-ghanem-reject-invalid-email-request.png)

![Joseph Ghanem — Reject invalid email — actual response](postman/003-joseph-ghanem-reject-invalid-email-response.png)

### Joseph Ghanem — Reject privileged public registration

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/register` — actual HTTP 403.

![Joseph Ghanem — Reject privileged public registration — actual request](postman/004-joseph-ghanem-reject-privileged-public-registration-request.png)

![Joseph Ghanem — Reject privileged public registration — actual response](postman/004-joseph-ghanem-reject-privileged-public-registration-response.png)

### Joseph Ghanem — Login admin

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/login` — actual HTTP 200.

![Joseph Ghanem — Login admin — actual request](postman/005-joseph-ghanem-login-admin-request.png)

![Joseph Ghanem — Login admin — actual response](postman/005-joseph-ghanem-login-admin-response.png)

### Joseph Ghanem — Login analyst

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/login` — actual HTTP 200.

![Joseph Ghanem — Login analyst — actual request](postman/006-joseph-ghanem-login-analyst-request.png)

![Joseph Ghanem — Login analyst — actual response](postman/006-joseph-ghanem-login-analyst-response.png)

### Joseph Ghanem — Login employee

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/login` — actual HTTP 200.

![Joseph Ghanem — Login employee — actual request](postman/007-joseph-ghanem-login-employee-request.png)

![Joseph Ghanem — Login employee — actual response](postman/007-joseph-ghanem-login-employee-response.png)

### Joseph Ghanem — Login auditor

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/login` — actual HTTP 200.

![Joseph Ghanem — Login auditor — actual request](postman/008-joseph-ghanem-login-auditor-request.png)

![Joseph Ghanem — Login auditor — actual response](postman/008-joseph-ghanem-login-auditor-response.png)

### Joseph Ghanem — Reject wrong password

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/login` — actual HTTP 401.

![Joseph Ghanem — Reject wrong password — actual request](postman/009-joseph-ghanem-reject-wrong-password-request.png)

![Joseph Ghanem — Reject wrong password — actual response](postman/009-joseph-ghanem-reject-wrong-password-response.png)

### Joseph Ghanem — Reject missing token

`GET http://127.0.0.1:55665/Joseph-Ghanem/users` — actual HTTP 401.

![Joseph Ghanem — Reject missing token — actual request](postman/010-joseph-ghanem-reject-missing-token-request.png)

![Joseph Ghanem — Reject missing token — actual response](postman/010-joseph-ghanem-reject-missing-token-response.png)

### Joseph Ghanem — List users as admin

`GET http://127.0.0.1:55665/Joseph-Ghanem/users` — actual HTTP 200.

![Joseph Ghanem — List users as admin — actual request](postman/011-joseph-ghanem-list-users-as-admin-request.png)

![Joseph Ghanem — List users as admin — actual response](postman/011-joseph-ghanem-list-users-as-admin-response.png)

### Joseph Ghanem — List users as auditor

`GET http://127.0.0.1:55665/Joseph-Ghanem/users` — actual HTTP 200.

![Joseph Ghanem — List users as auditor — actual request](postman/012-joseph-ghanem-list-users-as-auditor-request.png)

![Joseph Ghanem — List users as auditor — actual response](postman/012-joseph-ghanem-list-users-as-auditor-response.png)

### Joseph Ghanem — Get own user profile

`GET http://127.0.0.1:55665/Joseph-Ghanem/users/evidence_employee` — actual HTTP 200.

![Joseph Ghanem — Get own user profile — actual request](postman/013-joseph-ghanem-get-own-user-profile-request.png)

![Joseph Ghanem — Get own user profile — actual response](postman/013-joseph-ghanem-get-own-user-profile-response.png)

### Joseph Ghanem — Reject access to another profile

`GET http://127.0.0.1:55665/Joseph-Ghanem/users/evidence_admin` — actual HTTP 403.

![Joseph Ghanem — Reject access to another profile — actual request](postman/014-joseph-ghanem-reject-access-to-another-profile-request.png)

![Joseph Ghanem — Reject access to another profile — actual response](postman/014-joseph-ghanem-reject-access-to-another-profile-response.png)

### Joseph Ghanem — User not found

`GET http://127.0.0.1:55665/Joseph-Ghanem/users/nonexistent_1792485338708` — actual HTTP 404.

![Joseph Ghanem — User not found — actual request](postman/015-joseph-ghanem-user-not-found-request.png)

![Joseph Ghanem — User not found — actual response](postman/015-joseph-ghanem-user-not-found-response.png)

### Joseph Ghanem — Update own profile

`PUT http://127.0.0.1:55665/Joseph-Ghanem/users/3` — actual HTTP 200.

![Joseph Ghanem — Update own profile — actual request](postman/016-joseph-ghanem-update-own-profile-request.png)

![Joseph Ghanem — Update own profile — actual response](postman/016-joseph-ghanem-update-own-profile-response.png)

### Joseph Ghanem — View role and permissions

`GET http://127.0.0.1:55665/Joseph-Ghanem/users/2/permissions` — actual HTTP 200.

![Joseph Ghanem — View role and permissions — actual request](postman/017-joseph-ghanem-view-role-and-permissions-request.png)

![Joseph Ghanem — View role and permissions — actual response](postman/017-joseph-ghanem-view-role-and-permissions-response.png)

### Joseph Ghanem — Administrator creates analyst

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/register` — actual HTTP 201.

![Joseph Ghanem — Administrator creates analyst — actual request](postman/018-joseph-ghanem-administrator-creates-analyst-request.png)

![Joseph Ghanem — Administrator creates analyst — actual response](postman/018-joseph-ghanem-administrator-creates-analyst-response.png)

### Joseph Ghanem — Assign auditor role

`PUT http://127.0.0.1:55665/Joseph-Ghanem/users/7/role` — actual HTTP 200.

![Joseph Ghanem — Assign auditor role — actual request](postman/019-joseph-ghanem-assign-auditor-role-request.png)

![Joseph Ghanem — Assign auditor role — actual response](postman/019-joseph-ghanem-assign-auditor-role-response.png)

### Joseph Ghanem — Remove privileged role

`DELETE http://127.0.0.1:55665/Joseph-Ghanem/users/7/role` — actual HTTP 200.

![Joseph Ghanem — Remove privileged role — actual request](postman/020-joseph-ghanem-remove-privileged-role-request.png)

![Joseph Ghanem — Remove privileged role — actual response](postman/020-joseph-ghanem-remove-privileged-role-response.png)

### Joseph Ghanem — Set account Inactive

`PUT http://127.0.0.1:55665/Joseph-Ghanem/users/7/status` — actual HTTP 200.

![Joseph Ghanem — Set account Inactive — actual request](postman/021-joseph-ghanem-set-account-inactive-request.png)

![Joseph Ghanem — Set account Inactive — actual response](postman/021-joseph-ghanem-set-account-inactive-response.png)

### Joseph Ghanem — Set account Suspended

`PUT http://127.0.0.1:55665/Joseph-Ghanem/users/7/status` — actual HTTP 200.

![Joseph Ghanem — Set account Suspended — actual request](postman/022-joseph-ghanem-set-account-suspended-request.png)

![Joseph Ghanem — Set account Suspended — actual response](postman/022-joseph-ghanem-set-account-suspended-response.png)

### Joseph Ghanem — Set account Active

`PUT http://127.0.0.1:55665/Joseph-Ghanem/users/7/status` — actual HTTP 200.

![Joseph Ghanem — Set account Active — actual request](postman/023-joseph-ghanem-set-account-active-request.png)

![Joseph Ghanem — Set account Active — actual response](postman/023-joseph-ghanem-set-account-active-response.png)

### Joseph Ghanem — Reject employee user deletion

`DELETE http://127.0.0.1:55665/Joseph-Ghanem/users/7` — actual HTTP 403.

![Joseph Ghanem — Reject employee user deletion — actual request](postman/024-joseph-ghanem-reject-employee-user-deletion-request.png)

![Joseph Ghanem — Reject employee user deletion — actual response](postman/024-joseph-ghanem-reject-employee-user-deletion-response.png)

### Joseph Ghanem — Delete managed demo user

`DELETE http://127.0.0.1:55665/Joseph-Ghanem/users/7` — actual HTTP 204.

![Joseph Ghanem — Delete managed demo user — actual request](postman/025-joseph-ghanem-delete-managed-demo-user-request.png)

![Joseph Ghanem — Delete managed demo user — actual response](postman/025-joseph-ghanem-delete-managed-demo-user-response.png)

### Joseph Ghanem — Delete public demo user or preserve referenced audit history

`DELETE http://127.0.0.1:55665/Joseph-Ghanem/users/5` — actual HTTP 409.

![Joseph Ghanem — Delete public demo user or preserve referenced audit history — actual request](postman/026-joseph-ghanem-delete-public-demo-user-or-preserve-referenced-audit-history-request.png)

![Joseph Ghanem — Delete public demo user or preserve referenced audit history — actual response](postman/026-joseph-ghanem-delete-public-demo-user-or-preserve-referenced-audit-history-response.png)

### Joseph Ghanem — Reject invalid IP

`POST http://127.0.0.1:55666/Joseph-Ghanem/assets` — actual HTTP 422.

![Joseph Ghanem — Reject invalid IP — actual request](postman/027-joseph-ghanem-reject-invalid-ip-request.png)

![Joseph Ghanem — Reject invalid IP — actual response](postman/027-joseph-ghanem-reject-invalid-ip-response.png)

### Joseph Ghanem — Create asset

`POST http://127.0.0.1:55666/Joseph-Ghanem/assets` — actual HTTP 201.

![Joseph Ghanem — Create asset — actual request](postman/028-joseph-ghanem-create-asset-request.png)

![Joseph Ghanem — Create asset — actual response](postman/028-joseph-ghanem-create-asset-response.png)

### Joseph Ghanem — List assets

`GET http://127.0.0.1:55666/Joseph-Ghanem/assets` — actual HTTP 200.

![Joseph Ghanem — List assets — actual request](postman/029-joseph-ghanem-list-assets-request.png)

![Joseph Ghanem — List assets — actual response](postman/029-joseph-ghanem-list-assets-response.png)

### Joseph Ghanem — Get specific asset

`GET http://127.0.0.1:55666/Joseph-Ghanem/assets/1` — actual HTTP 200.

![Joseph Ghanem — Get specific asset — actual request](postman/030-joseph-ghanem-get-specific-asset-request.png)

![Joseph Ghanem — Get specific asset — actual response](postman/030-joseph-ghanem-get-specific-asset-response.png)

### Joseph Ghanem — Asset not found

`GET http://127.0.0.1:55666/Joseph-Ghanem/assets/2147483647` — actual HTTP 404.

![Joseph Ghanem — Asset not found — actual request](postman/031-joseph-ghanem-asset-not-found-request.png)

![Joseph Ghanem — Asset not found — actual response](postman/031-joseph-ghanem-asset-not-found-response.png)

### Joseph Ghanem — Reject employee assets access

`GET http://127.0.0.1:55666/Joseph-Ghanem/assets` — actual HTTP 403.

![Joseph Ghanem — Reject employee assets access — actual request](postman/032-joseph-ghanem-reject-employee-assets-access-request.png)

![Joseph Ghanem — Reject employee assets access — actual response](postman/032-joseph-ghanem-reject-employee-assets-access-response.png)

### Joseph Ghanem — Search assets by name

`GET http://127.0.0.1:55666/Joseph-Ghanem/assets/search?name=Postman` — actual HTTP 200.

![Joseph Ghanem — Search assets by name — actual request](postman/033-joseph-ghanem-search-assets-by-name-request.png)

![Joseph Ghanem — Search assets by name — actual response](postman/033-joseph-ghanem-search-assets-by-name-response.png)

### Joseph Ghanem — Search assets by asset_type

`GET http://127.0.0.1:55666/Joseph-Ghanem/assets/search?asset_type=Server` — actual HTTP 200.

![Joseph Ghanem — Search assets by asset_type — actual request](postman/034-joseph-ghanem-search-assets-by-asset-type-request.png)

![Joseph Ghanem — Search assets by asset_type — actual response](postman/034-joseph-ghanem-search-assets-by-asset-type-response.png)

### Joseph Ghanem — Search assets by ip_address

`GET http://127.0.0.1:55666/Joseph-Ghanem/assets/search?ip_address=192.0.2.20` — actual HTTP 200.

![Joseph Ghanem — Search assets by ip_address — actual request](postman/035-joseph-ghanem-search-assets-by-ip-address-request.png)

![Joseph Ghanem — Search assets by ip_address — actual response](postman/035-joseph-ghanem-search-assets-by-ip-address-response.png)

### Joseph Ghanem — Search assets by department

`GET http://127.0.0.1:55666/Joseph-Ghanem/assets/search?department=Demo` — actual HTTP 200.

![Joseph Ghanem — Search assets by department — actual request](postman/036-joseph-ghanem-search-assets-by-department-request.png)

![Joseph Ghanem — Search assets by department — actual response](postman/036-joseph-ghanem-search-assets-by-department-response.png)

### Joseph Ghanem — Search assets by criticality

`GET http://127.0.0.1:55666/Joseph-Ghanem/assets/search?criticality=High` — actual HTTP 200.

![Joseph Ghanem — Search assets by criticality — actual request](postman/037-joseph-ghanem-search-assets-by-criticality-request.png)

![Joseph Ghanem — Search assets by criticality — actual response](postman/037-joseph-ghanem-search-assets-by-criticality-response.png)

### Joseph Ghanem — Update asset status

`PUT http://127.0.0.1:55666/Joseph-Ghanem/assets/1` — actual HTTP 200.

![Joseph Ghanem — Update asset status — actual request](postman/038-joseph-ghanem-update-asset-status-request.png)

![Joseph Ghanem — Update asset status — actual response](postman/038-joseph-ghanem-update-asset-status-response.png)

### Joseph Ghanem — Reject unauthorized asset deletion

`DELETE http://127.0.0.1:55666/Joseph-Ghanem/assets/1` — actual HTTP 403.

![Joseph Ghanem — Reject unauthorized asset deletion — actual request](postman/039-joseph-ghanem-reject-unauthorized-asset-deletion-request.png)

![Joseph Ghanem — Reject unauthorized asset deletion — actual response](postman/039-joseph-ghanem-reject-unauthorized-asset-deletion-response.png)

### Joseph Ghanem — Create removable asset

`POST http://127.0.0.1:55666/Joseph-Ghanem/assets` — actual HTTP 201.

![Joseph Ghanem — Create removable asset — actual request](postman/040-joseph-ghanem-create-removable-asset-request.png)

![Joseph Ghanem — Create removable asset — actual response](postman/040-joseph-ghanem-create-removable-asset-response.png)

### Joseph Ghanem — Delete unreferenced asset

`DELETE http://127.0.0.1:55666/Joseph-Ghanem/assets/2` — actual HTTP 204.

![Joseph Ghanem — Delete unreferenced asset — actual request](postman/041-joseph-ghanem-delete-unreferenced-asset-request.png)

![Joseph Ghanem — Delete unreferenced asset — actual response](postman/041-joseph-ghanem-delete-unreferenced-asset-response.png)

### Joseph Ghanem — Get asset history

`GET http://127.0.0.1:55666/Joseph-Ghanem/assets/1/history` — actual HTTP 200.

![Joseph Ghanem — Get asset history — actual request](postman/042-joseph-ghanem-get-asset-history-request.png)

![Joseph Ghanem — Get asset history — actual response](postman/042-joseph-ghanem-get-asset-history-response.png)

### Joseph Ghanem — Create incident as reporter

`POST http://127.0.0.1:55667/Joseph-Ghanem/incidents` — actual HTTP 201.

![Joseph Ghanem — Create incident as reporter — actual request](postman/043-joseph-ghanem-create-incident-as-reporter-request.png)

![Joseph Ghanem — Create incident as reporter — actual response](postman/043-joseph-ghanem-create-incident-as-reporter-response.png)

### Joseph Ghanem — Reject invalid severity

`POST http://127.0.0.1:55667/Joseph-Ghanem/incidents` — actual HTTP 422.

![Joseph Ghanem — Reject invalid severity — actual request](postman/044-joseph-ghanem-reject-invalid-severity-request.png)

![Joseph Ghanem — Reject invalid severity — actual response](postman/044-joseph-ghanem-reject-invalid-severity-response.png)

### Joseph Ghanem — List submitted incidents

`GET http://127.0.0.1:55667/Joseph-Ghanem/incidents` — actual HTTP 200.

![Joseph Ghanem — List submitted incidents — actual request](postman/045-joseph-ghanem-list-submitted-incidents-request.png)

![Joseph Ghanem — List submitted incidents — actual response](postman/045-joseph-ghanem-list-submitted-incidents-response.png)

### Joseph Ghanem — List all incidents

`GET http://127.0.0.1:55667/Joseph-Ghanem/incidents` — actual HTTP 200.

![Joseph Ghanem — List all incidents — actual request](postman/046-joseph-ghanem-list-all-incidents-request.png)

![Joseph Ghanem — List all incidents — actual response](postman/046-joseph-ghanem-list-all-incidents-response.png)

### Joseph Ghanem — Get incident

`GET http://127.0.0.1:55667/Joseph-Ghanem/incidents/1` — actual HTTP 200.

![Joseph Ghanem — Get incident — actual request](postman/047-joseph-ghanem-get-incident-request.png)

![Joseph Ghanem — Get incident — actual response](postman/047-joseph-ghanem-get-incident-response.png)

### Joseph Ghanem — Incident not found

`GET http://127.0.0.1:55667/Joseph-Ghanem/incidents/2147483647` — actual HTTP 404.

![Joseph Ghanem — Incident not found — actual request](postman/048-joseph-ghanem-incident-not-found-request.png)

![Joseph Ghanem — Incident not found — actual response](postman/048-joseph-ghanem-incident-not-found-response.png)

### Joseph Ghanem — Reject employee assignment

`PUT http://127.0.0.1:55667/Joseph-Ghanem/incidents/1/assign` — actual HTTP 403.

![Joseph Ghanem — Reject employee assignment — actual request](postman/049-joseph-ghanem-reject-employee-assignment-request.png)

![Joseph Ghanem — Reject employee assignment — actual response](postman/049-joseph-ghanem-reject-employee-assignment-response.png)

### Joseph Ghanem — Reject nonanalyst assignee

`PUT http://127.0.0.1:55667/Joseph-Ghanem/incidents/1/assign` — actual HTTP 422.

![Joseph Ghanem — Reject nonanalyst assignee — actual request](postman/050-joseph-ghanem-reject-nonanalyst-assignee-request.png)

![Joseph Ghanem — Reject nonanalyst assignee — actual response](postman/050-joseph-ghanem-reject-nonanalyst-assignee-response.png)

### Joseph Ghanem — Assign incident

`PUT http://127.0.0.1:55667/Joseph-Ghanem/incidents/1/assign` — actual HTTP 200.

![Joseph Ghanem — Assign incident — actual request](postman/051-joseph-ghanem-assign-incident-request.png)

![Joseph Ghanem — Assign incident — actual response](postman/051-joseph-ghanem-assign-incident-response.png)

### Joseph Ghanem — List assigned incidents

`GET http://127.0.0.1:55667/Joseph-Ghanem/incidents` — actual HTTP 200.

![Joseph Ghanem — List assigned incidents — actual request](postman/052-joseph-ghanem-list-assigned-incidents-request.png)

![Joseph Ghanem — List assigned incidents — actual response](postman/052-joseph-ghanem-list-assigned-incidents-response.png)

### Joseph Ghanem — Read related asset

`GET http://127.0.0.1:55666/Joseph-Ghanem/assets/1` — actual HTTP 200.

![Joseph Ghanem — Read related asset — actual request](postman/053-joseph-ghanem-read-related-asset-request.png)

![Joseph Ghanem — Read related asset — actual response](postman/053-joseph-ghanem-read-related-asset-response.png)

### Joseph Ghanem — Reject skipped lifecycle step

`PUT http://127.0.0.1:55667/Joseph-Ghanem/incidents/1/status` — actual HTTP 409.

![Joseph Ghanem — Reject skipped lifecycle step — actual request](postman/054-joseph-ghanem-reject-skipped-lifecycle-step-request.png)

![Joseph Ghanem — Reject skipped lifecycle step — actual response](postman/054-joseph-ghanem-reject-skipped-lifecycle-step-response.png)

### Joseph Ghanem — Reject employee status change

`PUT http://127.0.0.1:55667/Joseph-Ghanem/incidents/1/status` — actual HTTP 403.

![Joseph Ghanem — Reject employee status change — actual request](postman/055-joseph-ghanem-reject-employee-status-change-request.png)

![Joseph Ghanem — Reject employee status change — actual response](postman/055-joseph-ghanem-reject-employee-status-change-response.png)

### Joseph Ghanem — Add investigation note

`POST http://127.0.0.1:55667/Joseph-Ghanem/incidents/1/notes` — actual HTTP 201.

![Joseph Ghanem — Add investigation note — actual request](postman/056-joseph-ghanem-add-investigation-note-request.png)

![Joseph Ghanem — Add investigation note — actual response](postman/056-joseph-ghanem-add-investigation-note-response.png)

### Joseph Ghanem — Advance to Under Investigation

`PUT http://127.0.0.1:55667/Joseph-Ghanem/incidents/1/status` — actual HTTP 200.

![Joseph Ghanem — Advance to Under Investigation — actual request](postman/057-joseph-ghanem-advance-to-under-investigation-request.png)

![Joseph Ghanem — Advance to Under Investigation — actual response](postman/057-joseph-ghanem-advance-to-under-investigation-response.png)

### Joseph Ghanem — Advance to Mitigated

`PUT http://127.0.0.1:55667/Joseph-Ghanem/incidents/1/status` — actual HTTP 200.

![Joseph Ghanem — Advance to Mitigated — actual request](postman/058-joseph-ghanem-advance-to-mitigated-request.png)

![Joseph Ghanem — Advance to Mitigated — actual response](postman/058-joseph-ghanem-advance-to-mitigated-response.png)

### Joseph Ghanem — Advance to Resolved

`PUT http://127.0.0.1:55667/Joseph-Ghanem/incidents/1/status` — actual HTTP 200.

![Joseph Ghanem — Advance to Resolved — actual request](postman/059-joseph-ghanem-advance-to-resolved-request.png)

![Joseph Ghanem — Advance to Resolved — actual response](postman/059-joseph-ghanem-advance-to-resolved-response.png)

### Joseph Ghanem — Advance to Closed

`PUT http://127.0.0.1:55667/Joseph-Ghanem/incidents/1/status` — actual HTTP 200.

![Joseph Ghanem — Advance to Closed — actual request](postman/060-joseph-ghanem-advance-to-closed-request.png)

![Joseph Ghanem — Advance to Closed — actual response](postman/060-joseph-ghanem-advance-to-closed-response.png)

### Joseph Ghanem — Retrieve final incident and notes

`GET http://127.0.0.1:55667/Joseph-Ghanem/incidents/1` — actual HTTP 200.

![Joseph Ghanem — Retrieve final incident and notes — actual request](postman/061-joseph-ghanem-retrieve-final-incident-and-notes-request.png)

![Joseph Ghanem — Retrieve final incident and notes — actual response](postman/061-joseph-ghanem-retrieve-final-incident-and-notes-response.png)

### Joseph Ghanem — Reject referenced asset deletion

`DELETE http://127.0.0.1:55666/Joseph-Ghanem/assets/1` — actual HTTP 409.

![Joseph Ghanem — Reject referenced asset deletion — actual request](postman/062-joseph-ghanem-reject-referenced-asset-deletion-request.png)

![Joseph Ghanem — Reject referenced asset deletion — actual response](postman/062-joseph-ghanem-reject-referenced-asset-deletion-response.png)

### Joseph Ghanem — Reject note on closed incident

`POST http://127.0.0.1:55667/Joseph-Ghanem/incidents/1/notes` — actual HTTP 409.

![Joseph Ghanem — Reject note on closed incident — actual request](postman/063-joseph-ghanem-reject-note-on-closed-incident-request.png)

![Joseph Ghanem — Reject note on closed incident — actual response](postman/063-joseph-ghanem-reject-note-on-closed-incident-response.png)

### Tamer Lammam — Login admin

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/login` — actual HTTP 200.

![Tamer Lammam — Login admin — actual request](postman/064-tamer-lammam-login-admin-request.png)

![Tamer Lammam — Login admin — actual response](postman/064-tamer-lammam-login-admin-response.png)

### Tamer Lammam — Login analyst

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/login` — actual HTTP 200.

![Tamer Lammam — Login analyst — actual request](postman/065-tamer-lammam-login-analyst-request.png)

![Tamer Lammam — Login analyst — actual response](postman/065-tamer-lammam-login-analyst-response.png)

### Tamer Lammam — Login employee

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/login` — actual HTTP 200.

![Tamer Lammam — Login employee — actual request](postman/066-tamer-lammam-login-employee-request.png)

![Tamer Lammam — Login employee — actual response](postman/066-tamer-lammam-login-employee-response.png)

### Tamer Lammam — Login auditor

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/login` — actual HTTP 200.

![Tamer Lammam — Login auditor — actual request](postman/067-tamer-lammam-login-auditor-request.png)

![Tamer Lammam — Login auditor — actual response](postman/067-tamer-lammam-login-auditor-response.png)

### Tamer Lammam — Reject failed login

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/login` — actual HTTP 401.

![Tamer Lammam — Reject failed login — actual request](postman/068-tamer-lammam-reject-failed-login-request.png)

![Tamer Lammam — Reject failed login — actual response](postman/068-tamer-lammam-reject-failed-login-response.png)

### Tamer Lammam — Create synthetic reporting asset

`POST http://127.0.0.1:55666/Joseph-Ghanem/assets` — actual HTTP 201.

![Tamer Lammam — Create synthetic reporting asset — actual request](postman/069-tamer-lammam-create-synthetic-reporting-asset-request.png)

![Tamer Lammam — Create synthetic reporting asset — actual response](postman/069-tamer-lammam-create-synthetic-reporting-asset-response.png)

### Tamer Lammam — Create synthetic reporting incident

`POST http://127.0.0.1:55667/Joseph-Ghanem/incidents` — actual HTTP 201.

![Tamer Lammam — Create synthetic reporting incident — actual request](postman/070-tamer-lammam-create-synthetic-reporting-incident-request.png)

![Tamer Lammam — Create synthetic reporting incident — actual response](postman/070-tamer-lammam-create-synthetic-reporting-incident-response.png)

### Tamer Lammam — Create critical vulnerability through Joe API

`POST http://127.0.0.1:55671/Joe-Dib/vulnerabilities` — actual HTTP 201.

![Tamer Lammam — Create critical vulnerability through Joe API — actual request](postman/071-tamer-lammam-create-critical-vulnerability-through-joe-api-request.png)

![Tamer Lammam — Create critical vulnerability through Joe API — actual response](postman/071-tamer-lammam-create-critical-vulnerability-through-joe-api-response.png)

### Tamer Lammam — Create medium vulnerability through Joe API

`POST http://127.0.0.1:55671/Joe-Dib/vulnerabilities` — actual HTTP 201.

![Tamer Lammam — Create medium vulnerability through Joe API — actual request](postman/072-tamer-lammam-create-medium-vulnerability-through-joe-api-request.png)

![Tamer Lammam — Create medium vulnerability through Joe API — actual response](postman/072-tamer-lammam-create-medium-vulnerability-through-joe-api-response.png)

### Tamer Lammam — Advance second vulnerability for status grouping

`PUT http://127.0.0.1:55671/Joe-Dib/vulnerabilities/2` — actual HTTP 200.

![Tamer Lammam — Advance second vulnerability for status grouping — actual request](postman/073-tamer-lammam-advance-second-vulnerability-for-status-grouping-request.png)

![Tamer Lammam — Advance second vulnerability for status grouping — actual response](postman/073-tamer-lammam-advance-second-vulnerability-for-status-grouping-response.png)

### Tamer Lammam — Create domain threat

`POST http://127.0.0.1:55668/Tamer-Lammam/threats` — actual HTTP 201.

![Tamer Lammam — Create domain threat — actual request](postman/074-tamer-lammam-create-domain-threat-request.png)

![Tamer Lammam — Create domain threat — actual response](postman/074-tamer-lammam-create-domain-threat-response.png)

### Tamer Lammam — Reject duplicate indicator

`POST http://127.0.0.1:55668/Tamer-Lammam/threats` — actual HTTP 409.

![Tamer Lammam — Reject duplicate indicator — actual request](postman/075-tamer-lammam-reject-duplicate-indicator-request.png)

![Tamer Lammam — Reject duplicate indicator — actual response](postman/075-tamer-lammam-reject-duplicate-indicator-response.png)

### Tamer Lammam — Create IPv6 threat

`POST http://127.0.0.1:55668/Tamer-Lammam/threats` — actual HTTP 201.

![Tamer Lammam — Create IPv6 threat — actual request](postman/076-tamer-lammam-create-ipv6-threat-request.png)

![Tamer Lammam — Create IPv6 threat — actual response](postman/076-tamer-lammam-create-ipv6-threat-response.png)

### Tamer Lammam — Create file hash threat

`POST http://127.0.0.1:55668/Tamer-Lammam/threats` — actual HTTP 201.

![Tamer Lammam — Create file hash threat — actual request](postman/077-tamer-lammam-create-file-hash-threat-request.png)

![Tamer Lammam — Create file hash threat — actual response](postman/077-tamer-lammam-create-file-hash-threat-response.png)

### Tamer Lammam — Reject invalid IP

`POST http://127.0.0.1:55668/Tamer-Lammam/threats` — actual HTTP 422.

![Tamer Lammam — Reject invalid IP — actual request](postman/078-tamer-lammam-reject-invalid-ip-request.png)

![Tamer Lammam — Reject invalid IP — actual response](postman/078-tamer-lammam-reject-invalid-ip-response.png)

### Tamer Lammam — Reject URL as domain

`POST http://127.0.0.1:55668/Tamer-Lammam/threats` — actual HTTP 422.

![Tamer Lammam — Reject URL as domain — actual request](postman/079-tamer-lammam-reject-url-as-domain-request.png)

![Tamer Lammam — Reject URL as domain — actual response](postman/079-tamer-lammam-reject-url-as-domain-response.png)

### Tamer Lammam — Reject invalid hash

`POST http://127.0.0.1:55668/Tamer-Lammam/threats` — actual HTTP 422.

![Tamer Lammam — Reject invalid hash — actual request](postman/080-tamer-lammam-reject-invalid-hash-request.png)

![Tamer Lammam — Reject invalid hash — actual response](postman/080-tamer-lammam-reject-invalid-hash-response.png)

### Tamer Lammam — Reject invalid severity

`POST http://127.0.0.1:55668/Tamer-Lammam/threats` — actual HTTP 422.

![Tamer Lammam — Reject invalid severity — actual request](postman/081-tamer-lammam-reject-invalid-severity-request.png)

![Tamer Lammam — Reject invalid severity — actual response](postman/081-tamer-lammam-reject-invalid-severity-response.png)

### Tamer Lammam — Reject missing required fields

`POST http://127.0.0.1:55668/Tamer-Lammam/threats` — actual HTTP 422.

![Tamer Lammam — Reject missing required fields — actual request](postman/082-tamer-lammam-reject-missing-required-fields-request.png)

![Tamer Lammam — Reject missing required fields — actual response](postman/082-tamer-lammam-reject-missing-required-fields-response.png)

### Tamer Lammam — Reject analyst threat creation

`POST http://127.0.0.1:55668/Tamer-Lammam/threats` — actual HTTP 403.

![Tamer Lammam — Reject analyst threat creation — actual request](postman/083-tamer-lammam-reject-analyst-threat-creation-request.png)

![Tamer Lammam — Reject analyst threat creation — actual response](postman/083-tamer-lammam-reject-analyst-threat-creation-response.png)

### Tamer Lammam — Reject missing authentication

`GET http://127.0.0.1:55668/Tamer-Lammam/threats` — actual HTTP 401.

![Tamer Lammam — Reject missing authentication — actual request](postman/084-tamer-lammam-reject-missing-authentication-request.png)

![Tamer Lammam — Reject missing authentication — actual response](postman/084-tamer-lammam-reject-missing-authentication-response.png)

### Tamer Lammam — List threats

`GET http://127.0.0.1:55668/Tamer-Lammam/threats?limit=200` — actual HTTP 200.

![Tamer Lammam — List threats — actual request](postman/085-tamer-lammam-list-threats-request.png)

![Tamer Lammam — List threats — actual response](postman/085-tamer-lammam-list-threats-response.png)

### Tamer Lammam — Auditor can list threats

`GET http://127.0.0.1:55668/Tamer-Lammam/threats` — actual HTTP 200.

![Tamer Lammam — Auditor can list threats — actual request](postman/086-tamer-lammam-auditor-can-list-threats-request.png)

![Tamer Lammam — Auditor can list threats — actual response](postman/086-tamer-lammam-auditor-can-list-threats-response.png)

### Tamer Lammam — Employee cannot read threats

`GET http://127.0.0.1:55668/Tamer-Lammam/threats` — actual HTTP 403.

![Tamer Lammam — Employee cannot read threats — actual request](postman/087-tamer-lammam-employee-cannot-read-threats-request.png)

![Tamer Lammam — Employee cannot read threats — actual response](postman/087-tamer-lammam-employee-cannot-read-threats-response.png)

### Tamer Lammam — Retrieve threat

`GET http://127.0.0.1:55668/Tamer-Lammam/threats/1` — actual HTTP 200.

![Tamer Lammam — Retrieve threat — actual request](postman/088-tamer-lammam-retrieve-threat-request.png)

![Tamer Lammam — Retrieve threat — actual response](postman/088-tamer-lammam-retrieve-threat-response.png)

### Tamer Lammam — Missing threat

`GET http://127.0.0.1:55668/Tamer-Lammam/threats/2147483647` — actual HTTP 404.

![Tamer Lammam — Missing threat — actual request](postman/089-tamer-lammam-missing-threat-request.png)

![Tamer Lammam — Missing threat — actual response](postman/089-tamer-lammam-missing-threat-response.png)

### Tamer Lammam — Search threats by type value severity source

`GET http://127.0.0.1:55668/Tamer-Lammam/threats/search?threat_type=Domain&threat_value=1792485338708.example&severity=Critical&source=Tamer` — actual HTTP 200.

![Tamer Lammam — Search threats by type value severity source — actual request](postman/090-tamer-lammam-search-threats-by-type-value-severity-source-request.png)

![Tamer Lammam — Search threats by type value severity source — actual response](postman/090-tamer-lammam-search-threats-by-type-value-severity-source-response.png)

### Tamer Lammam — Auditor search denied by selected matrix

`GET http://127.0.0.1:55668/Tamer-Lammam/threats/search` — actual HTTP 403.

![Tamer Lammam — Auditor search denied by selected matrix — actual request](postman/091-tamer-lammam-auditor-search-denied-by-selected-matrix-request.png)

![Tamer Lammam — Auditor search denied by selected matrix — actual response](postman/091-tamer-lammam-auditor-search-denied-by-selected-matrix-response.png)

### Tamer Lammam — Update threat

`PUT http://127.0.0.1:55668/Tamer-Lammam/threats/1` — actual HTTP 200.

![Tamer Lammam — Update threat — actual request](postman/092-tamer-lammam-update-threat-request.png)

![Tamer Lammam — Update threat — actual response](postman/092-tamer-lammam-update-threat-response.png)

### Tamer Lammam — Reject analyst update

`PUT http://127.0.0.1:55668/Tamer-Lammam/threats/1` — actual HTTP 403.

![Tamer Lammam — Reject analyst update — actual request](postman/093-tamer-lammam-reject-analyst-update-request.png)

![Tamer Lammam — Reject analyst update — actual response](postman/093-tamer-lammam-reject-analyst-update-response.png)

### Tamer Lammam — Reject empty update

`PUT http://127.0.0.1:55668/Tamer-Lammam/threats/1` — actual HTTP 422.

![Tamer Lammam — Reject empty update — actual request](postman/094-tamer-lammam-reject-empty-update-request.png)

![Tamer Lammam — Reject empty update — actual response](postman/094-tamer-lammam-reject-empty-update-response.png)

### Tamer Lammam — Create removable threat

`POST http://127.0.0.1:55668/Tamer-Lammam/threats` — actual HTTP 201.

![Tamer Lammam — Create removable threat — actual request](postman/095-tamer-lammam-create-removable-threat-request.png)

![Tamer Lammam — Create removable threat — actual response](postman/095-tamer-lammam-create-removable-threat-response.png)

### Tamer Lammam — Reject analyst deletion

`DELETE http://127.0.0.1:55668/Tamer-Lammam/threats/5` — actual HTTP 403.

![Tamer Lammam — Reject analyst deletion — actual request](postman/096-tamer-lammam-reject-analyst-deletion-request.png)

![Tamer Lammam — Reject analyst deletion — actual response](postman/096-tamer-lammam-reject-analyst-deletion-response.png)

### Tamer Lammam — Delete threat

`DELETE http://127.0.0.1:55668/Tamer-Lammam/threats/5` — actual HTTP 204.

![Tamer Lammam — Delete threat — actual request](postman/097-tamer-lammam-delete-threat-request.png)

![Tamer Lammam — Delete threat — actual response](postman/097-tamer-lammam-delete-threat-response.png)

### Tamer Lammam — Deleted threat is missing

`GET http://127.0.0.1:55668/Tamer-Lammam/threats/5` — actual HTTP 404.

![Tamer Lammam — Deleted threat is missing — actual request](postman/098-tamer-lammam-deleted-threat-is-missing-request.png)

![Tamer Lammam — Deleted threat is missing — actual response](postman/098-tamer-lammam-deleted-threat-is-missing-response.png)

### Tamer Lammam — Create administrator log

`POST http://127.0.0.1:55669/Tamer-Lammam/logs` — actual HTTP 201.

![Tamer Lammam — Create administrator log — actual request](postman/099-tamer-lammam-create-administrator-log-request.png)

![Tamer Lammam — Create administrator log — actual response](postman/099-tamer-lammam-create-administrator-log-response.png)

### Tamer Lammam — Reject analyst log creation

`POST http://127.0.0.1:55669/Tamer-Lammam/logs` — actual HTTP 403.

![Tamer Lammam — Reject analyst log creation — actual request](postman/100-tamer-lammam-reject-analyst-log-creation-request.png)

![Tamer Lammam — Reject analyst log creation — actual response](postman/100-tamer-lammam-reject-analyst-log-creation-response.png)

### Tamer Lammam — Reject invalid log severity

`POST http://127.0.0.1:55669/Tamer-Lammam/logs` — actual HTTP 422.

![Tamer Lammam — Reject invalid log severity — actual request](postman/101-tamer-lammam-reject-invalid-log-severity-request.png)

![Tamer Lammam — Reject invalid log severity — actual response](postman/101-tamer-lammam-reject-invalid-log-severity-response.png)

### Tamer Lammam — List logs

`GET http://127.0.0.1:55669/Tamer-Lammam/logs?limit=200` — actual HTTP 200.

![Tamer Lammam — List logs — actual request](postman/102-tamer-lammam-list-logs-request.png)

![Tamer Lammam — List logs — actual response](postman/102-tamer-lammam-list-logs-response.png)

### Tamer Lammam — Analyst cannot list all logs

`GET http://127.0.0.1:55669/Tamer-Lammam/logs` — actual HTTP 403.

![Tamer Lammam — Analyst cannot list all logs — actual request](postman/103-tamer-lammam-analyst-cannot-list-all-logs-request.png)

![Tamer Lammam — Analyst cannot list all logs — actual response](postman/103-tamer-lammam-analyst-cannot-list-all-logs-response.png)

### Tamer Lammam — Retrieve log

`GET http://127.0.0.1:55669/Tamer-Lammam/logs/75` — actual HTTP 200.

![Tamer Lammam — Retrieve log — actual request](postman/104-tamer-lammam-retrieve-log-request.png)

![Tamer Lammam — Retrieve log — actual response](postman/104-tamer-lammam-retrieve-log-response.png)

### Tamer Lammam — Missing log

`GET http://127.0.0.1:55669/Tamer-Lammam/logs/2147483647` — actual HTTP 404.

![Tamer Lammam — Missing log — actual request](postman/105-tamer-lammam-missing-log-request.png)

![Tamer Lammam — Missing log — actual response](postman/105-tamer-lammam-missing-log-response.png)

### Tamer Lammam — Search logs by combined filters

`GET http://127.0.0.1:55669/Tamer-Lammam/logs/search?user_id=3&action=manual_review&severity=Information&related_service=tamer_verification` — actual HTTP 200.

![Tamer Lammam — Search logs by combined filters — actual request](postman/106-tamer-lammam-search-logs-by-combined-filters-request.png)

![Tamer Lammam — Search logs by combined filters — actual response](postman/106-tamer-lammam-search-logs-by-combined-filters-response.png)

### Tamer Lammam — Analyst can search logs

`GET http://127.0.0.1:55669/Tamer-Lammam/logs/search?action=login_failed` — actual HTTP 200.

![Tamer Lammam — Analyst can search logs — actual request](postman/107-tamer-lammam-analyst-can-search-logs-request.png)

![Tamer Lammam — Analyst can search logs — actual response](postman/107-tamer-lammam-analyst-can-search-logs-response.png)

### Tamer Lammam — Reject invalid search date

`GET http://127.0.0.1:55669/Tamer-Lammam/logs/search?date=invalid` — actual HTTP 422.

![Tamer Lammam — Reject invalid search date — actual request](postman/108-tamer-lammam-reject-invalid-search-date-request.png)

![Tamer Lammam — Reject invalid search date — actual response](postman/108-tamer-lammam-reject-invalid-search-date-response.png)

### Tamer Lammam — Retrieve logs by user

`GET http://127.0.0.1:55669/Tamer-Lammam/logs/user/3` — actual HTTP 200.

![Tamer Lammam — Retrieve logs by user — actual request](postman/109-tamer-lammam-retrieve-logs-by-user-request.png)

![Tamer Lammam — Retrieve logs by user — actual response](postman/109-tamer-lammam-retrieve-logs-by-user-response.png)

### Tamer Lammam — Create existing user with no personal activity

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/register` — actual HTTP 201.

![Tamer Lammam — Create existing user with no personal activity — actual request](postman/110-tamer-lammam-create-existing-user-with-no-personal-activity-request.png)

![Tamer Lammam — Create existing user with no personal activity — actual response](postman/110-tamer-lammam-create-existing-user-with-no-personal-activity-response.png)

### Tamer Lammam — Existing user with no logs

`GET http://127.0.0.1:55669/Tamer-Lammam/logs/user/8` — actual HTTP 200.

![Tamer Lammam — Existing user with no logs — actual request](postman/111-tamer-lammam-existing-user-with-no-logs-request.png)

![Tamer Lammam — Existing user with no logs — actual response](postman/111-tamer-lammam-existing-user-with-no-logs-response.png)

### Tamer Lammam — Missing log user

`GET http://127.0.0.1:55669/Tamer-Lammam/logs/user/2147483647` — actual HTTP 404.

![Tamer Lammam — Missing log user — actual request](postman/112-tamer-lammam-missing-log-user-request.png)

![Tamer Lammam — Missing log user — actual response](postman/112-tamer-lammam-missing-log-user-response.png)

### Tamer Lammam — Logs have no update API

`PUT http://127.0.0.1:55669/Tamer-Lammam/logs/75` — actual HTTP 405.

![Tamer Lammam — Logs have no update API — actual request](postman/113-tamer-lammam-logs-have-no-update-api-request.png)

![Tamer Lammam — Logs have no update API — actual response](postman/113-tamer-lammam-logs-have-no-update-api-response.png)

### Tamer Lammam — Reject auditor log deletion

`DELETE http://127.0.0.1:55669/Tamer-Lammam/logs/75` — actual HTTP 403.

![Tamer Lammam — Reject auditor log deletion — actual request](postman/114-tamer-lammam-reject-auditor-log-deletion-request.png)

![Tamer Lammam — Reject auditor log deletion — actual response](postman/114-tamer-lammam-reject-auditor-log-deletion-response.png)

### Tamer Lammam — Delete log as administrator

`DELETE http://127.0.0.1:55669/Tamer-Lammam/logs/75` — actual HTTP 204.

![Tamer Lammam — Delete log as administrator — actual request](postman/115-tamer-lammam-delete-log-as-administrator-request.png)

![Tamer Lammam — Delete log as administrator — actual response](postman/115-tamer-lammam-delete-log-as-administrator-response.png)

### Tamer Lammam — Service audit delivery

`POST http://127.0.0.1:55669/Tamer-Lammam/logs` — actual HTTP 201.

![Tamer Lammam — Service audit delivery — actual request](postman/116-tamer-lammam-service-audit-delivery-request.png)

![Tamer Lammam — Service audit delivery — actual response](postman/116-tamer-lammam-service-audit-delivery-response.png)

### Tamer Lammam — Service retry is deduplicated

`POST http://127.0.0.1:55669/Tamer-Lammam/logs` — actual HTTP 200.

![Tamer Lammam — Service retry is deduplicated — actual request](postman/117-tamer-lammam-service-retry-is-deduplicated-request.png)

![Tamer Lammam — Service retry is deduplicated — actual response](postman/117-tamer-lammam-service-retry-is-deduplicated-response.png)

### Tamer Lammam — Conflicting retry key rejected

`POST http://127.0.0.1:55669/Tamer-Lammam/logs` — actual HTTP 409.

![Tamer Lammam — Conflicting retry key rejected — actual request](postman/118-tamer-lammam-conflicting-retry-key-rejected-request.png)

![Tamer Lammam — Conflicting retry key rejected — actual response](postman/118-tamer-lammam-conflicting-retry-key-rejected-response.png)

### Tamer Lammam — Generate summary report

`GET http://127.0.0.1:55670/Tamer-Lammam/reports/summary` — actual HTTP 200.

![Tamer Lammam — Generate summary report — actual request](postman/119-tamer-lammam-generate-summary-report-request.png)

![Tamer Lammam — Generate summary report — actual response](postman/119-tamer-lammam-generate-summary-report-response.png)

### Tamer Lammam — Generate incidents report

`GET http://127.0.0.1:55670/Tamer-Lammam/reports/incidents` — actual HTTP 200.

![Tamer Lammam — Generate incidents report — actual request](postman/120-tamer-lammam-generate-incidents-report-request.png)

![Tamer Lammam — Generate incidents report — actual response](postman/120-tamer-lammam-generate-incidents-report-response.png)

### Tamer Lammam — Generate assets report

`GET http://127.0.0.1:55670/Tamer-Lammam/reports/assets` — actual HTTP 200.

![Tamer Lammam — Generate assets report — actual request](postman/121-tamer-lammam-generate-assets-report-request.png)

![Tamer Lammam — Generate assets report — actual response](postman/121-tamer-lammam-generate-assets-report-response.png)

### Tamer Lammam — Generate threats report

`GET http://127.0.0.1:55670/Tamer-Lammam/reports/threats` — actual HTTP 200.

![Tamer Lammam — Generate threats report — actual request](postman/122-tamer-lammam-generate-threats-report-request.png)

![Tamer Lammam — Generate threats report — actual response](postman/122-tamer-lammam-generate-threats-report-response.png)

### Tamer Lammam — Generate activity report

`GET http://127.0.0.1:55670/Tamer-Lammam/reports/activity` — actual HTTP 200.

![Tamer Lammam — Generate activity report — actual request](postman/123-tamer-lammam-generate-activity-report-request.png)

![Tamer Lammam — Generate activity report — actual response](postman/123-tamer-lammam-generate-activity-report-response.png)

### Tamer Lammam — Generate vulnerabilities report from Joe API

`GET http://127.0.0.1:55670/Tamer-Lammam/reports/vulnerabilities` — actual HTTP 200.

![Tamer Lammam — Generate vulnerabilities report from Joe API — actual request](postman/124-tamer-lammam-generate-vulnerabilities-report-from-joe-api-request.png)

![Tamer Lammam — Generate vulnerabilities report from Joe API — actual response](postman/124-tamer-lammam-generate-vulnerabilities-report-from-joe-api-response.png)

### Tamer Lammam — Reject analyst report access

`GET http://127.0.0.1:55670/Tamer-Lammam/reports/summary` — actual HTTP 403.

![Tamer Lammam — Reject analyst report access — actual request](postman/125-tamer-lammam-reject-analyst-report-access-request.png)

![Tamer Lammam — Reject analyst report access — actual response](postman/125-tamer-lammam-reject-analyst-report-access-response.png)

### Tamer Lammam — Reject employee report access

`GET http://127.0.0.1:55670/Tamer-Lammam/reports/activity` — actual HTTP 403.

![Tamer Lammam — Reject employee report access — actual request](postman/126-tamer-lammam-reject-employee-report-access-request.png)

![Tamer Lammam — Reject employee report access — actual response](postman/126-tamer-lammam-reject-employee-report-access-response.png)

### Joe Dib — Login admin

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/login` — actual HTTP 200.

![Joe Dib — Login admin — actual request](postman/127-joe-dib-login-admin-request.png)

![Joe Dib — Login admin — actual response](postman/127-joe-dib-login-admin-response.png)

### Joe Dib — Login analyst

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/login` — actual HTTP 200.

![Joe Dib — Login analyst — actual request](postman/128-joe-dib-login-analyst-request.png)

![Joe Dib — Login analyst — actual response](postman/128-joe-dib-login-analyst-response.png)

### Joe Dib — Login employee

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/login` — actual HTTP 200.

![Joe Dib — Login employee — actual request](postman/129-joe-dib-login-employee-request.png)

![Joe Dib — Login employee — actual response](postman/129-joe-dib-login-employee-response.png)

### Joe Dib — Login auditor

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/login` — actual HTTP 200.

![Joe Dib — Login auditor — actual request](postman/130-joe-dib-login-auditor-request.png)

![Joe Dib — Login auditor — actual response](postman/130-joe-dib-login-auditor-response.png)

### Joe Dib — Reject incorrect password

`POST http://127.0.0.1:55665/Joseph-Ghanem/users/login` — actual HTTP 401.

![Joe Dib — Reject incorrect password — actual request](postman/131-joe-dib-reject-incorrect-password-request.png)

![Joe Dib — Reject incorrect password — actual response](postman/131-joe-dib-reject-incorrect-password-response.png)

### Joe Dib — Create affected asset

`POST http://127.0.0.1:55666/Joseph-Ghanem/assets` — actual HTTP 201.

![Joe Dib — Create affected asset — actual request](postman/132-joe-dib-create-affected-asset-request.png)

![Joe Dib — Create affected asset — actual response](postman/132-joe-dib-create-affected-asset-response.png)

### Joe Dib — Create vulnerability

`POST http://127.0.0.1:55671/Joe-Dib/vulnerabilities` — actual HTTP 201.

![Joe Dib — Create vulnerability — actual request](postman/133-joe-dib-create-vulnerability-request.png)

![Joe Dib — Create vulnerability — actual response](postman/133-joe-dib-create-vulnerability-response.png)

### Joe Dib — Create second vulnerability

`POST http://127.0.0.1:55671/Joe-Dib/vulnerabilities` — actual HTTP 201.

![Joe Dib — Create second vulnerability — actual request](postman/134-joe-dib-create-second-vulnerability-request.png)

![Joe Dib — Create second vulnerability — actual response](postman/134-joe-dib-create-second-vulnerability-response.png)

### Joe Dib — List vulnerabilities

`GET http://127.0.0.1:55671/Joe-Dib/vulnerabilities?limit=2` — actual HTTP 200.

![Joe Dib — List vulnerabilities — actual request](postman/135-joe-dib-list-vulnerabilities-request.png)

![Joe Dib — List vulnerabilities — actual response](postman/135-joe-dib-list-vulnerabilities-response.png)

### Joe Dib — Retrieve vulnerability

`GET http://127.0.0.1:55671/Joe-Dib/vulnerabilities/3` — actual HTTP 200.

![Joe Dib — Retrieve vulnerability — actual request](postman/136-joe-dib-retrieve-vulnerability-request.png)

![Joe Dib — Retrieve vulnerability — actual response](postman/136-joe-dib-retrieve-vulnerability-response.png)

### Joe Dib — Search by CVE

`GET http://127.0.0.1:55671/Joe-Dib/vulnerabilities/search?cve_identifier=CVE-2026-10001` — actual HTTP 200.

![Joe Dib — Search by CVE — actual request](postman/137-joe-dib-search-by-cve-request.png)

![Joe Dib — Search by CVE — actual response](postman/137-joe-dib-search-by-cve-response.png)

### Joe Dib — Search by severity and asset

`GET http://127.0.0.1:55671/Joe-Dib/vulnerabilities/search?severity=Critical&asset_id=4` — actual HTTP 200.

![Joe Dib — Search by severity and asset — actual request](postman/138-joe-dib-search-by-severity-and-asset-request.png)

![Joe Dib — Search by severity and asset — actual response](postman/138-joe-dib-search-by-severity-and-asset-response.png)

### Joe Dib — Search open vulnerabilities

`GET http://127.0.0.1:55671/Joe-Dib/vulnerabilities/search?status=Open` — actual HTTP 200.

![Joe Dib — Search open vulnerabilities — actual request](postman/139-joe-dib-search-open-vulnerabilities-request.png)

![Joe Dib — Search open vulnerabilities — actual response](postman/139-joe-dib-search-open-vulnerabilities-response.png)

### Joe Dib — Missing vulnerability

`GET http://127.0.0.1:55671/Joe-Dib/vulnerabilities/2147483647` — actual HTTP 404.

![Joe Dib — Missing vulnerability — actual request](postman/140-joe-dib-missing-vulnerability-request.png)

![Joe Dib — Missing vulnerability — actual response](postman/140-joe-dib-missing-vulnerability-response.png)

### Joe Dib — Reject employee vulnerability access

`GET http://127.0.0.1:55671/Joe-Dib/vulnerabilities` — actual HTTP 403.

![Joe Dib — Reject employee vulnerability access — actual request](postman/141-joe-dib-reject-employee-vulnerability-access-request.png)

![Joe Dib — Reject employee vulnerability access — actual response](postman/141-joe-dib-reject-employee-vulnerability-access-response.png)

### Joe Dib — Reject unauthenticated access

`GET http://127.0.0.1:55671/Joe-Dib/vulnerabilities` — actual HTTP 401.

![Joe Dib — Reject unauthenticated access — actual request](postman/142-joe-dib-reject-unauthenticated-access-request.png)

![Joe Dib — Reject unauthenticated access — actual response](postman/142-joe-dib-reject-unauthenticated-access-response.png)

### Joe Dib — Reject CVSS outside range

`POST http://127.0.0.1:55671/Joe-Dib/vulnerabilities` — actual HTTP 422.

![Joe Dib — Reject CVSS outside range — actual request](postman/143-joe-dib-reject-cvss-outside-range-request.png)

![Joe Dib — Reject CVSS outside range — actual response](postman/143-joe-dib-reject-cvss-outside-range-response.png)

### Joe Dib — Reject skipped vulnerability transition

`PUT http://127.0.0.1:55671/Joe-Dib/vulnerabilities/3` — actual HTTP 409.

![Joe Dib — Reject skipped vulnerability transition — actual request](postman/144-joe-dib-reject-skipped-vulnerability-transition-request.png)

![Joe Dib — Reject skipped vulnerability transition — actual response](postman/144-joe-dib-reject-skipped-vulnerability-transition-response.png)

### Joe Dib — Update vulnerability details

`PUT http://127.0.0.1:55671/Joe-Dib/vulnerabilities/3` — actual HTTP 200.

![Joe Dib — Update vulnerability details — actual request](postman/145-joe-dib-update-vulnerability-details-request.png)

![Joe Dib — Update vulnerability details — actual response](postman/145-joe-dib-update-vulnerability-details-response.png)

### Joe Dib — Advance vulnerability to Under Investigation

`PUT http://127.0.0.1:55671/Joe-Dib/vulnerabilities/3` — actual HTTP 200.

![Joe Dib — Advance vulnerability to Under Investigation — actual request](postman/146-joe-dib-advance-vulnerability-to-under-investigation-request.png)

![Joe Dib — Advance vulnerability to Under Investigation — actual response](postman/146-joe-dib-advance-vulnerability-to-under-investigation-response.png)

### Joe Dib — Advance vulnerability to In Progress

`PUT http://127.0.0.1:55671/Joe-Dib/vulnerabilities/3` — actual HTTP 200.

![Joe Dib — Advance vulnerability to In Progress — actual request](postman/147-joe-dib-advance-vulnerability-to-in-progress-request.png)

![Joe Dib — Advance vulnerability to In Progress — actual response](postman/147-joe-dib-advance-vulnerability-to-in-progress-response.png)

### Joe Dib — Advance vulnerability to Resolved

`PUT http://127.0.0.1:55671/Joe-Dib/vulnerabilities/3` — actual HTTP 200.

![Joe Dib — Advance vulnerability to Resolved — actual request](postman/148-joe-dib-advance-vulnerability-to-resolved-request.png)

![Joe Dib — Advance vulnerability to Resolved — actual response](postman/148-joe-dib-advance-vulnerability-to-resolved-response.png)

### Joe Dib — Advance vulnerability to Closed

`PUT http://127.0.0.1:55671/Joe-Dib/vulnerabilities/3` — actual HTTP 200.

![Joe Dib — Advance vulnerability to Closed — actual request](postman/149-joe-dib-advance-vulnerability-to-closed-request.png)

![Joe Dib — Advance vulnerability to Closed — actual response](postman/149-joe-dib-advance-vulnerability-to-closed-response.png)

### Joe Dib — Reject analyst vulnerability deletion

`DELETE http://127.0.0.1:55671/Joe-Dib/vulnerabilities/4` — actual HTTP 403.

![Joe Dib — Reject analyst vulnerability deletion — actual request](postman/150-joe-dib-reject-analyst-vulnerability-deletion-request.png)

![Joe Dib — Reject analyst vulnerability deletion — actual response](postman/150-joe-dib-reject-analyst-vulnerability-deletion-response.png)

### Joe Dib — Delete second vulnerability

`DELETE http://127.0.0.1:55671/Joe-Dib/vulnerabilities/4` — actual HTTP 204.

![Joe Dib — Delete second vulnerability — actual request](postman/151-joe-dib-delete-second-vulnerability-request.png)

![Joe Dib — Delete second vulnerability — actual response](postman/151-joe-dib-delete-second-vulnerability-response.png)

### Joe Dib — Create Security Alert

`POST http://127.0.0.1:55672/Joe-Dib/notifications` — actual HTTP 201.

![Joe Dib — Create Security Alert — actual request](postman/152-joe-dib-create-security-alert-request.png)

![Joe Dib — Create Security Alert — actual response](postman/152-joe-dib-create-security-alert-response.png)

### Joe Dib — Create System Notification

`POST http://127.0.0.1:55672/Joe-Dib/notifications` — actual HTTP 201.

![Joe Dib — Create System Notification — actual request](postman/153-joe-dib-create-system-notification-request.png)

![Joe Dib — Create System Notification — actual response](postman/153-joe-dib-create-system-notification-response.png)

### Joe Dib — Create Threat Alert

`POST http://127.0.0.1:55672/Joe-Dib/notifications` — actual HTTP 201.

![Joe Dib — Create Threat Alert — actual request](postman/154-joe-dib-create-threat-alert-request.png)

![Joe Dib — Create Threat Alert — actual response](postman/154-joe-dib-create-threat-alert-response.png)

### Joe Dib — Create Vulnerability Alert

`POST http://127.0.0.1:55672/Joe-Dib/notifications` — actual HTTP 201.

![Joe Dib — Create Vulnerability Alert — actual request](postman/155-joe-dib-create-vulnerability-alert-request.png)

![Joe Dib — Create Vulnerability Alert — actual response](postman/155-joe-dib-create-vulnerability-alert-response.png)

### Joe Dib — Create Incident Assignment

`POST http://127.0.0.1:55672/Joe-Dib/notifications` — actual HTTP 201.

![Joe Dib — Create Incident Assignment — actual request](postman/156-joe-dib-create-incident-assignment-request.png)

![Joe Dib — Create Incident Assignment — actual response](postman/156-joe-dib-create-incident-assignment-response.png)

### Joe Dib — Retrieve user notifications

`GET http://127.0.0.1:55672/Joe-Dib/notifications/user/3` — actual HTTP 200.

![Joe Dib — Retrieve user notifications — actual request](postman/157-joe-dib-retrieve-user-notifications-request.png)

![Joe Dib — Retrieve user notifications — actual response](postman/157-joe-dib-retrieve-user-notifications-response.png)

### Joe Dib — Retrieve notification

`GET http://127.0.0.1:55672/Joe-Dib/notifications/25` — actual HTTP 200.

![Joe Dib — Retrieve notification — actual request](postman/158-joe-dib-retrieve-notification-request.png)

![Joe Dib — Retrieve notification — actual response](postman/158-joe-dib-retrieve-notification-response.png)

### Joe Dib — Missing notification

`GET http://127.0.0.1:55672/Joe-Dib/notifications/2147483647` — actual HTTP 404.

![Joe Dib — Missing notification — actual request](postman/159-joe-dib-missing-notification-request.png)

![Joe Dib — Missing notification — actual response](postman/159-joe-dib-missing-notification-response.png)

### Joe Dib — Mark notification read

`PUT http://127.0.0.1:55672/Joe-Dib/notifications/25/read` — actual HTTP 200.

![Joe Dib — Mark notification read — actual request](postman/160-joe-dib-mark-notification-read-request.png)

![Joe Dib — Mark notification read — actual response](postman/160-joe-dib-mark-notification-read-response.png)

### Joe Dib — Repeat mark-read preserves timestamp

`PUT http://127.0.0.1:55672/Joe-Dib/notifications/25/read` — actual HTTP 200.

![Joe Dib — Repeat mark-read preserves timestamp — actual request](postman/161-joe-dib-repeat-mark-read-preserves-timestamp-request.png)

![Joe Dib — Repeat mark-read preserves timestamp — actual response](postman/161-joe-dib-repeat-mark-read-preserves-timestamp-response.png)

### Joe Dib — Search read notifications

`GET http://127.0.0.1:55672/Joe-Dib/notifications/search?status=Read` — actual HTTP 200.

![Joe Dib — Search read notifications — actual request](postman/162-joe-dib-search-read-notifications-request.png)

![Joe Dib — Search read notifications — actual response](postman/162-joe-dib-search-read-notifications-response.png)

### Joe Dib — Search type and severity

`GET http://127.0.0.1:55672/Joe-Dib/notifications/search?notification_type=Security%20Alert&severity=Medium` — actual HTTP 200.

![Joe Dib — Search type and severity — actual request](postman/163-joe-dib-search-type-and-severity-request.png)

![Joe Dib — Search type and severity — actual response](postman/163-joe-dib-search-type-and-severity-response.png)

### Joe Dib — Search user

`GET http://127.0.0.1:55672/Joe-Dib/notifications/search?user_id=3` — actual HTTP 200.

![Joe Dib — Search user — actual request](postman/164-joe-dib-search-user-request.png)

![Joe Dib — Search user — actual response](postman/164-joe-dib-search-user-response.png)

### Joe Dib — Reject another user’s notification access

`GET http://127.0.0.1:55672/Joe-Dib/notifications/25` — actual HTTP 403.

![Joe Dib — Reject another user’s notification access — actual request](postman/165-joe-dib-reject-another-user-s-notification-access-request.png)

![Joe Dib — Reject another user’s notification access — actual response](postman/165-joe-dib-reject-another-user-s-notification-access-response.png)

### Joe Dib — Reject auditor mark-read

`PUT http://127.0.0.1:55672/Joe-Dib/notifications/25/read` — actual HTTP 403.

![Joe Dib — Reject auditor mark-read — actual request](postman/166-joe-dib-reject-auditor-mark-read-request.png)

![Joe Dib — Reject auditor mark-read — actual response](postman/166-joe-dib-reject-auditor-mark-read-response.png)

### Joe Dib — Reject employee search

`GET http://127.0.0.1:55672/Joe-Dib/notifications/search` — actual HTTP 403.

![Joe Dib — Reject employee search — actual request](postman/167-joe-dib-reject-employee-search-request.png)

![Joe Dib — Reject employee search — actual response](postman/167-joe-dib-reject-employee-search-response.png)

### Joe Dib — Reject employee notification deletion

`DELETE http://127.0.0.1:55672/Joe-Dib/notifications/25` — actual HTTP 403.

![Joe Dib — Reject employee notification deletion — actual request](postman/168-joe-dib-reject-employee-notification-deletion-request.png)

![Joe Dib — Reject employee notification deletion — actual response](postman/168-joe-dib-reject-employee-notification-deletion-response.png)

### Joe Dib — Delete notification

`DELETE http://127.0.0.1:55672/Joe-Dib/notifications/25` — actual HTTP 204.

![Joe Dib — Delete notification — actual request](postman/169-joe-dib-delete-notification-request.png)

![Joe Dib — Delete notification — actual response](postman/169-joe-dib-delete-notification-response.png)

### Joe Dib — Create playbook

`POST http://127.0.0.1:55673/Joe-Dib/playbooks` — actual HTTP 201.

![Joe Dib — Create playbook — actual request](postman/170-joe-dib-create-playbook-request.png)

![Joe Dib — Create playbook — actual response](postman/170-joe-dib-create-playbook-response.png)

### Joe Dib — Create second playbook

`POST http://127.0.0.1:55673/Joe-Dib/playbooks` — actual HTTP 201.

![Joe Dib — Create second playbook — actual request](postman/171-joe-dib-create-second-playbook-request.png)

![Joe Dib — Create second playbook — actual response](postman/171-joe-dib-create-second-playbook-response.png)

### Joe Dib — List playbooks

`GET http://127.0.0.1:55673/Joe-Dib/playbooks?limit=2` — actual HTTP 200.

![Joe Dib — List playbooks — actual request](postman/172-joe-dib-list-playbooks-request.png)

![Joe Dib — List playbooks — actual response](postman/172-joe-dib-list-playbooks-response.png)

### Joe Dib — Missing playbook

`GET http://127.0.0.1:55673/Joe-Dib/playbooks/2147483647` — actual HTTP 404.

![Joe Dib — Missing playbook — actual request](postman/173-joe-dib-missing-playbook-request.png)

![Joe Dib — Missing playbook — actual response](postman/173-joe-dib-missing-playbook-response.png)

### Joe Dib — Add response step 1

`POST http://127.0.0.1:55673/Joe-Dib/playbooks/1/actions` — actual HTTP 201.

![Joe Dib — Add response step 1 — actual request](postman/174-joe-dib-add-response-step-1-request.png)

![Joe Dib — Add response step 1 — actual response](postman/174-joe-dib-add-response-step-1-response.png)

### Joe Dib — Add response step 2

`POST http://127.0.0.1:55673/Joe-Dib/playbooks/1/actions` — actual HTTP 201.

![Joe Dib — Add response step 2 — actual request](postman/175-joe-dib-add-response-step-2-request.png)

![Joe Dib — Add response step 2 — actual response](postman/175-joe-dib-add-response-step-2-response.png)

### Joe Dib — Reject duplicate action step

`POST http://127.0.0.1:55673/Joe-Dib/playbooks/1/actions` — actual HTTP 409.

![Joe Dib — Reject duplicate action step — actual request](postman/176-joe-dib-reject-duplicate-action-step-request.png)

![Joe Dib — Reject duplicate action step — actual response](postman/176-joe-dib-reject-duplicate-action-step-response.png)

### Joe Dib — Reject out-of-order execution

`PUT http://127.0.0.1:55673/Joe-Dib/actions/2/status` — actual HTTP 409.

![Joe Dib — Reject out-of-order execution — actual request](postman/177-joe-dib-reject-out-of-order-execution-request.png)

![Joe Dib — Reject out-of-order execution — actual response](postman/177-joe-dib-reject-out-of-order-execution-response.png)

### Joe Dib — Reject skipped action lifecycle

`PUT http://127.0.0.1:55673/Joe-Dib/actions/1/status` — actual HTTP 409.

![Joe Dib — Reject skipped action lifecycle — actual request](postman/178-joe-dib-reject-skipped-action-lifecycle-request.png)

![Joe Dib — Reject skipped action lifecycle — actual response](postman/178-joe-dib-reject-skipped-action-lifecycle-response.png)

### Joe Dib — Step 1 In Progress

`PUT http://127.0.0.1:55673/Joe-Dib/actions/1/status` — actual HTTP 200.

![Joe Dib — Step 1 In Progress — actual request](postman/179-joe-dib-step-1-in-progress-request.png)

![Joe Dib — Step 1 In Progress — actual response](postman/179-joe-dib-step-1-in-progress-response.png)

### Joe Dib — Step 1 Completed

`PUT http://127.0.0.1:55673/Joe-Dib/actions/1/status` — actual HTTP 200.

![Joe Dib — Step 1 Completed — actual request](postman/180-joe-dib-step-1-completed-request.png)

![Joe Dib — Step 1 Completed — actual response](postman/180-joe-dib-step-1-completed-response.png)

### Joe Dib — Step 2 In Progress

`PUT http://127.0.0.1:55673/Joe-Dib/actions/2/status` — actual HTTP 200.

![Joe Dib — Step 2 In Progress — actual request](postman/181-joe-dib-step-2-in-progress-request.png)

![Joe Dib — Step 2 In Progress — actual response](postman/181-joe-dib-step-2-in-progress-response.png)

### Joe Dib — Step 2 Completed

`PUT http://127.0.0.1:55673/Joe-Dib/actions/2/status` — actual HTTP 200.

![Joe Dib — Step 2 Completed — actual request](postman/182-joe-dib-step-2-completed-request.png)

![Joe Dib — Step 2 Completed — actual response](postman/182-joe-dib-step-2-completed-response.png)

### Joe Dib — Retrieve playbook with history

`GET http://127.0.0.1:55673/Joe-Dib/playbooks/1` — actual HTTP 200.

![Joe Dib — Retrieve playbook with history — actual request](postman/183-joe-dib-retrieve-playbook-with-history-request.png)

![Joe Dib — Retrieve playbook with history — actual response](postman/183-joe-dib-retrieve-playbook-with-history-response.png)

### Joe Dib — Reject employee playbook access

`GET http://127.0.0.1:55673/Joe-Dib/playbooks` — actual HTTP 403.

![Joe Dib — Reject employee playbook access — actual request](postman/184-joe-dib-reject-employee-playbook-access-request.png)

![Joe Dib — Reject employee playbook access — actual response](postman/184-joe-dib-reject-employee-playbook-access-response.png)

### Joe Dib — Reject analyst playbook deletion

`DELETE http://127.0.0.1:55673/Joe-Dib/playbooks/2` — actual HTTP 403.

![Joe Dib — Reject analyst playbook deletion — actual request](postman/185-joe-dib-reject-analyst-playbook-deletion-request.png)

![Joe Dib — Reject analyst playbook deletion — actual response](postman/185-joe-dib-reject-analyst-playbook-deletion-response.png)

### Joe Dib — Delete second playbook

`DELETE http://127.0.0.1:55673/Joe-Dib/playbooks/2` — actual HTTP 204.

![Joe Dib — Delete second playbook — actual request](postman/186-joe-dib-delete-second-playbook-request.png)

![Joe Dib — Delete second playbook — actual response](postman/186-joe-dib-delete-second-playbook-response.png)

### Joe Dib — Generate integrated vulnerability report

`GET http://127.0.0.1:55670/Tamer-Lammam/reports/vulnerabilities` — actual HTTP 200.

![Joe Dib — Generate integrated vulnerability report — actual request](postman/187-joe-dib-generate-integrated-vulnerability-report-request.png)

![Joe Dib — Generate integrated vulnerability report — actual response](postman/187-joe-dib-generate-integrated-vulnerability-report-response.png)

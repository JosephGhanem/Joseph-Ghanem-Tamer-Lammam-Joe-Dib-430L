# Live application screenshots (Joseph Ghanem)

Captured from the running FastAPI Swagger UI using a separate temporary Chrome profile. These are real application responses, not Postman desktop screenshots. Each image crops the Request URL and Server response area; the curl section containing authorization tokens is outside the crop. The successful-login capture also ends before the token response body. No response text or image pixels were fabricated or edited. The JSON manifest records routes, roles, status codes, and capture times.

## Joseph Ghanem — Register employee

POST `/Joseph-Ghanem/users/register` — role: public; HTTP 201.

![Joseph Ghanem — Register employee](01-register-employee.png)

## Joseph Ghanem — Successful employee login

POST `/Joseph-Ghanem/users/login` — role: public; HTTP 200.

![Joseph Ghanem — Successful employee login](02-successful-employee-login.png)

## Joseph Ghanem — List users first page

GET `/Joseph-Ghanem/users` — role: auditor; HTTP 200.

![Joseph Ghanem — List users first page](03-list-users-first-page.png)

## Joseph Ghanem — User not found

GET `/Joseph-Ghanem/users/{username}` — role: admin; HTTP 404.

![Joseph Ghanem — User not found](04-user-not-found.png)

## Joseph Ghanem — Reject duplicate username

POST `/Joseph-Ghanem/users/register` — role: public; HTTP 409.

![Joseph Ghanem — Reject duplicate username](05-reject-duplicate-username.png)

## Joseph Ghanem — Reject incorrect login

POST `/Joseph-Ghanem/users/login` — role: public; HTTP 401.

![Joseph Ghanem — Reject incorrect login](06-reject-incorrect-login.png)

## Joseph Ghanem — Retrieve user profile

GET `/Joseph-Ghanem/users/{username}` — role: admin; HTTP 200.

![Joseph Ghanem — Retrieve user profile](07-retrieve-user-profile.png)

## Joseph Ghanem — Update user profile

PUT `/Joseph-Ghanem/users/{user_id}` — role: admin; HTTP 200.

![Joseph Ghanem — Update user profile](08-update-user-profile.png)

## Joseph Ghanem — Reject unauthorized user deletion

DELETE `/Joseph-Ghanem/users/{user_id}` — role: employee; HTTP 403.

![Joseph Ghanem — Reject unauthorized user deletion](09-reject-unauthorized-user-deletion.png)

## Joseph Ghanem — Delete unreferenced user

DELETE `/Joseph-Ghanem/users/{user_id}` — role: admin; HTTP 204.

![Joseph Ghanem — Delete unreferenced user](10-delete-unreferenced-user.png)

## Joseph Ghanem — Reject invalid asset IP

POST `/Joseph-Ghanem/assets` — role: admin; HTTP 422.

![Joseph Ghanem — Reject invalid asset IP](11-reject-invalid-asset-ip.png)

## Joseph Ghanem — Create asset

POST `/Joseph-Ghanem/assets` — role: admin; HTTP 201.

![Joseph Ghanem — Create asset](12-create-asset.png)

## Joseph Ghanem — List assets first page

GET `/Joseph-Ghanem/assets` — role: auditor; HTTP 200.

![Joseph Ghanem — List assets first page](13-list-assets-first-page.png)

## Joseph Ghanem — Retrieve specific asset

GET `/Joseph-Ghanem/assets/{asset_id}` — role: admin; HTTP 200.

![Joseph Ghanem — Retrieve specific asset](14-retrieve-specific-asset.png)

## Joseph Ghanem — Create removable asset

POST `/Joseph-Ghanem/assets` — role: admin; HTTP 201.

![Joseph Ghanem — Create removable asset](15-create-removable-asset.png)

## Joseph Ghanem — Delete unreferenced asset

DELETE `/Joseph-Ghanem/assets/{asset_id}` — role: admin; HTTP 204.

![Joseph Ghanem — Delete unreferenced asset](16-delete-unreferenced-asset.png)

## Joseph Ghanem — Update asset status

PUT `/Joseph-Ghanem/assets/{asset_id}` — role: admin; HTTP 200.

![Joseph Ghanem — Update asset status](17-update-asset-status.png)

## Joseph Ghanem — Search assets by IP

GET `/Joseph-Ghanem/assets/search` — role: auditor; HTTP 200.

![Joseph Ghanem — Search assets by IP](18-search-assets-by-ip.png)

## Joseph Ghanem — Reject employee asset access

GET `/Joseph-Ghanem/assets` — role: employee; HTTP 403.

![Joseph Ghanem — Reject employee asset access](19-reject-employee-asset-access.png)

## Joseph Ghanem — Asset not found

GET `/Joseph-Ghanem/assets/{asset_id}` — role: admin; HTTP 404.

![Joseph Ghanem — Asset not found](20-asset-not-found.png)

## Joseph Ghanem — Report incident

POST `/Joseph-Ghanem/incidents` — role: employee; HTTP 201.

![Joseph Ghanem — Report incident](21-report-incident.png)

## Joseph Ghanem — List incidents first page

GET `/Joseph-Ghanem/incidents` — role: auditor; HTTP 200.

![Joseph Ghanem — List incidents first page](22-list-incidents-first-page.png)

## Joseph Ghanem — Incident not found

GET `/Joseph-Ghanem/incidents/{incident_id}` — role: admin; HTTP 404.

![Joseph Ghanem — Incident not found](23-incident-not-found.png)

## Joseph Ghanem — Reject unauthorized incident assignment

PUT `/Joseph-Ghanem/incidents/{incident_id}/assign` — role: employee; HTTP 403.

![Joseph Ghanem — Reject unauthorized incident assignment](24-reject-unauthorized-incident-assignment.png)

## Joseph Ghanem — Assign incident to analyst

PUT `/Joseph-Ghanem/incidents/{incident_id}/assign` — role: admin; HTTP 200.

![Joseph Ghanem — Assign incident to analyst](25-assign-incident-to-analyst.png)

## Joseph Ghanem — Reject skipped lifecycle step

PUT `/Joseph-Ghanem/incidents/{incident_id}/status` — role: analyst; HTTP 409.

![Joseph Ghanem — Reject skipped lifecycle step](26-reject-skipped-lifecycle-step.png)

## Joseph Ghanem — Add investigation note

POST `/Joseph-Ghanem/incidents/{incident_id}/notes` — role: analyst; HTTP 201.

![Joseph Ghanem — Add investigation note](27-add-investigation-note.png)

## Joseph Ghanem — Advance incident to Under Investigation

PUT `/Joseph-Ghanem/incidents/{incident_id}/status` — role: analyst; HTTP 200.

![Joseph Ghanem — Advance incident to Under Investigation](28-advance-incident-to-under-investigation.png)

## Joseph Ghanem — Advance incident to Mitigated

PUT `/Joseph-Ghanem/incidents/{incident_id}/status` — role: analyst; HTTP 200.

![Joseph Ghanem — Advance incident to Mitigated](29-advance-incident-to-mitigated.png)

## Joseph Ghanem — Advance incident to Resolved

PUT `/Joseph-Ghanem/incidents/{incident_id}/status` — role: analyst; HTTP 200.

![Joseph Ghanem — Advance incident to Resolved](30-advance-incident-to-resolved.png)

## Joseph Ghanem — Advance incident to Closed

PUT `/Joseph-Ghanem/incidents/{incident_id}/status` — role: analyst; HTTP 200.

![Joseph Ghanem — Advance incident to Closed](31-advance-incident-to-closed.png)

## Joseph Ghanem — Retrieve incident and notes

GET `/Joseph-Ghanem/incidents/{incident_id}` — role: employee; HTTP 200.

![Joseph Ghanem — Retrieve incident and notes](32-retrieve-incident-and-notes.png)

## Joseph Ghanem — Reject deletion of referenced asset

DELETE `/Joseph-Ghanem/assets/{asset_id}` — role: admin; HTTP 409.

![Joseph Ghanem — Reject deletion of referenced asset](33-reject-deletion-of-referenced-asset.png)

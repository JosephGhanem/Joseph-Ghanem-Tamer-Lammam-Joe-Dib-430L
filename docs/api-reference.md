# API reference (Joseph Ghanem)

All routes below use the full-name prefix. Base URLs are Users `http://127.0.0.1:8001`, Assets `http://127.0.0.1:8002`, Incidents `http://127.0.0.1:8003`. Internal service endpoints are documented separately in the integration contracts.

Except registration, login, and health, send `Authorization: Bearer <access_token>`. Public registration is restricted to employees; administrators can send their token to create privileged accounts. Lists support limit (1–200, default 50) and offset (default 0).

Errors use `{"status":"error","message":"..."}` with optional validation `errors` containing field/message pairs. Codes: 401 unauthenticated or inactive, 403 denied, 404 missing record, 409 uniqueness/reference/lifecycle conflict, 422 invalid request, 503 unavailable dependency. Passwords and tokens are never echoed in validation errors.

Role and ownership rules are in the implementation report. The Postman collection supplies runnable requests and expected-status assertions. OpenAPI JSON snapshots supply machine-readable constraints and response schemas.

## Joseph Ghanem — Users and Identity

| Method | Endpoint | Purpose | Request / success response |
| --- | --- | --- | --- |
| GET | `/Joseph-Ghanem/health` | Health | none → 200 no body |
| POST | `/Joseph-Ghanem/users/register` | Register a user | Register → 201 UserView |
| POST | `/Joseph-Ghanem/users/login` | Log in with username or email | Login → 200 TokenView |
| GET | `/Joseph-Ghanem/users` | List users (administrator or auditor) | none → 200 array of UserView |
| | | Parameters: limit (query, integer), offset (query, integer) | |
| GET | `/Joseph-Ghanem/users/{username}` | Retrieve a user by username | none → 200 UserView |
| | | Parameters: username (path, string) | |
| PUT | `/Joseph-Ghanem/users/{user_id}` | Update a profile | ProfileUpdate → 200 UserView |
| | | Parameters: user_id (path, integer) | |
| DELETE | `/Joseph-Ghanem/users/{user_id}` | Delete an unreferenced user | none → 204 no body |
| | | Parameters: user_id (path, integer) | |
| PUT | `/Joseph-Ghanem/users/{user_id}/role` | Assign or change a user role | RoleUpdate → 200 UserView |
| | | Parameters: user_id (path, integer) | |
| DELETE | `/Joseph-Ghanem/users/{user_id}/role` | Remove a privileged role (revert to employee) | none → 200 UserView |
| | | Parameters: user_id (path, integer) | |
| PUT | `/Joseph-Ghanem/users/{user_id}/status` | Activate, deactivate, or suspend an account | StateUpdate → 200 UserView |
| | | Parameters: user_id (path, integer) | |
| GET | `/Joseph-Ghanem/users/{user_id}/permissions` | View a user role and permissions | none → 200 PermissionView |
| | | Parameters: user_id (path, integer) | |

### Schemas

**AccountStatus**: `Active`, `Inactive`, `Suspended`.

**Login**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| identifier | string | yes | minLength=1; maxLength=254; Username or email |
| password | string | yes | minLength=1; maxLength=128 |

**PermissionView**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| user_id | integer | yes |  |
| role | Role | yes |  |
| permissions | array of string | yes |  |

**ProfileUpdate**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| full_name | string / null | no |  |
| email | email / null | no |  |
| department | string / null | no |  |

**Register**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| full_name | string | yes | minLength=1; maxLength=150 |
| username | string | yes | minLength=3; maxLength=50; pattern=^[a-zA-Z0-9_.-]+$ |
| email | email | yes |  |
| password | string | yes | minLength=12; maxLength=128 |
| department | string | yes | minLength=1; maxLength=100 |
| role | Role | no | default=Regular Employee/User |

**Role**: `Security Administrator`, `Security Analyst`, `Regular Employee/User`, `Auditor`.

**RoleUpdate**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| role | Role | yes |  |

**StateUpdate**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| account_status | AccountStatus | yes |  |

**TokenView**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| access_token | string | yes |  |
| token_type | string | yes |  |
| expires_in | integer | yes |  |

**UserView**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| id | integer | yes |  |
| full_name | string | yes |  |
| username | string | yes |  |
| email | string | yes |  |
| department | string | yes |  |
| role | Role | yes |  |
| account_status | AccountStatus | yes |  |
| created_at | date-time | yes |  |
| last_login_at | date-time / null | yes |  |

## Joseph Ghanem — Asset Management

| Method | Endpoint | Purpose | Request / success response |
| --- | --- | --- | --- |
| GET | `/Joseph-Ghanem/health` | Health | none → 200 no body |
| POST | `/Joseph-Ghanem/assets` | Create an asset | AssetCreate → 201 AssetView |
| GET | `/Joseph-Ghanem/assets` | List assets | none → 200 array of AssetView |
| | | Parameters: limit (query, integer), offset (query, integer) | |
| GET | `/Joseph-Ghanem/assets/search` | Search assets by combined filters | none → 200 array of AssetView |
| | | Parameters: name (query, string / null), asset_type (query, AssetType / null), ip_address (query, string / null), department (query, string / null), criticality (query, Criticality / null), limit (query, integer), offset (query, integer) | |
| GET | `/Joseph-Ghanem/assets/{asset_id}` | Retrieve an asset | none → 200 AssetView |
| | | Parameters: asset_id (path, integer) | |
| PUT | `/Joseph-Ghanem/assets/{asset_id}` | Update an asset | AssetUpdate → 200 AssetView |
| | | Parameters: asset_id (path, integer) | |
| DELETE | `/Joseph-Ghanem/assets/{asset_id}` | Delete an unreferenced asset | none → 204 no body |
| | | Parameters: asset_id (path, integer) | |
| GET | `/Joseph-Ghanem/assets/{asset_id}/history` | Retrieve asset change history | none → 200 array of HistoryView |
| | | Parameters: asset_id (path, integer), limit (query, integer), offset (query, integer) | |

### Schemas

**AssetCreate**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| name | string | yes | minLength=1; maxLength=150 |
| asset_type | AssetType | yes |  |
| ip_address | string | yes |  |
| operating_system | string / null | no |  |
| department | string | yes | minLength=1; maxLength=100 |
| owner_id | integer | yes | exclusiveMinimum=0.0 |
| location | string / null | no |  |
| criticality | Criticality | yes |  |
| status | AssetStatus | no | default=Active |

**AssetStatus**: `Active`, `Inactive`, `Under Maintenance`.

**AssetType**: `Server`, `Workstation`, `Database`, `Application`, `Network Device`, `Cloud Resource`.

**AssetUpdate**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| name | string / null | no |  |
| owner_id | integer / null | no |  |
| department | string / null | no |  |
| criticality | Criticality / null | no |  |
| status | AssetStatus / null | no |  |
| location | string / null | no |  |
| operating_system | string / null | no |  |

**AssetView**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| name | string | yes | minLength=1; maxLength=150 |
| asset_type | AssetType | yes |  |
| ip_address | string | yes |  |
| operating_system | string / null | no |  |
| department | string | yes | minLength=1; maxLength=100 |
| owner_id | integer | yes | exclusiveMinimum=0.0 |
| location | string / null | no |  |
| criticality | Criticality | yes |  |
| status | AssetStatus | no | default=Active |
| id | integer | yes |  |

**Criticality**: `Low`, `Medium`, `High`, `Critical`.

**HistoryView**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| id | integer | yes |  |
| asset_id | integer | yes |  |
| actor_id | integer / null | yes |  |
| action | string | yes |  |
| snapshot | object | yes |  |
| created_at | date-time | yes |  |

## Joseph Ghanem — Incident Management

| Method | Endpoint | Purpose | Request / success response |
| --- | --- | --- | --- |
| GET | `/Joseph-Ghanem/health` | Health | none → 200 no body |
| POST | `/Joseph-Ghanem/incidents` | Report an incident | IncidentCreate → 201 IncidentView |
| GET | `/Joseph-Ghanem/incidents` | List incidents visible to the current user | none → 200 array of IncidentView |
| | | Parameters: limit (query, integer), offset (query, integer) | |
| GET | `/Joseph-Ghanem/incidents/{incident_id}` | Retrieve an incident and investigation notes | none → 200 IncidentDetail |
| | | Parameters: incident_id (path, integer) | |
| PUT | `/Joseph-Ghanem/incidents/{incident_id}/assign` | Assign an active security analyst | Assignment → 200 IncidentView |
| | | Parameters: incident_id (path, integer) | |
| PUT | `/Joseph-Ghanem/incidents/{incident_id}/status` | Advance one lifecycle step | StatusUpdate → 200 IncidentView |
| | | Parameters: incident_id (path, integer) | |
| POST | `/Joseph-Ghanem/incidents/{incident_id}/notes` | Add an investigation note | NoteCreate → 201 NoteView |
| | | Parameters: incident_id (path, integer) | |

### Schemas

**Assignment**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| analyst_id | integer | yes | exclusiveMinimum=0.0 |

**Criticality**: `Low`, `Medium`, `High`, `Critical`.

**IncidentCreate**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| title | string | yes | minLength=1; maxLength=200 |
| description | string | yes | minLength=1; maxLength=10000 |
| category | string | yes | minLength=1; maxLength=100 |
| severity | Criticality | yes |  |
| reporter_id | integer | yes | exclusiveMinimum=0.0 |
| asset_id | integer | yes | exclusiveMinimum=0.0 |

**IncidentDetail**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| title | string | yes | minLength=1; maxLength=200 |
| description | string | yes | minLength=1; maxLength=10000 |
| category | string | yes | minLength=1; maxLength=100 |
| severity | Criticality | yes |  |
| reporter_id | integer | yes | exclusiveMinimum=0.0 |
| asset_id | integer | yes | exclusiveMinimum=0.0 |
| id | integer | yes |  |
| assigned_analyst_id | integer / null | yes |  |
| status | IncidentStatus | yes |  |
| created_at | date-time | yes |  |
| resolved_at | date-time / null | yes |  |
| notes | array of NoteView | yes |  |

**IncidentStatus**: `Open`, `Under Investigation`, `Mitigated`, `Resolved`, `Closed`.

**IncidentView**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| title | string | yes | minLength=1; maxLength=200 |
| description | string | yes | minLength=1; maxLength=10000 |
| category | string | yes | minLength=1; maxLength=100 |
| severity | Criticality | yes |  |
| reporter_id | integer | yes | exclusiveMinimum=0.0 |
| asset_id | integer | yes | exclusiveMinimum=0.0 |
| id | integer | yes |  |
| assigned_analyst_id | integer / null | yes |  |
| status | IncidentStatus | yes |  |
| created_at | date-time | yes |  |
| resolved_at | date-time / null | yes |  |

**NoteCreate**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| content | string | yes | minLength=1; maxLength=10000 |

**NoteView**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| content | string | yes | minLength=1; maxLength=10000 |
| id | integer | yes |  |
| incident_id | integer | yes |  |
| analyst_id | integer | yes |  |
| created_at | date-time | yes |  |

**StatusUpdate**

| Field | Type | Required | Constraints / notes |
| --- | --- | --- | --- |
| status | IncidentStatus | yes |  |

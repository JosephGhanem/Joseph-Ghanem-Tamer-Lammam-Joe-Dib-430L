# Architecture and database planning

This is a preliminary sketch. All nine assignment-confirmed services are listed below; database and integration decisions remain proposals.

```mermaid
flowchart LR
    Client[Postman / API client] --> Users[Users and Identity]
    Client --> Assets[Assets]
    Client --> Incidents[Incidents]
    Assets -. owner reference .-> Users
    Incidents -. analyst reference .-> Users
    Incidents -. assignment notification contract .-> Notifications[Teammate notification service]
    Users -. audit contract .-> Audit[Teammate audit service]
    Assets -. audit contract .-> Audit
    Incidents -. audit contract .-> Audit
```

The sketch focuses on Joseph’s integration boundaries. The full service set is Users and Identity, Assets, Incidents, Threat Intelligence, Security Audit Logging, Security Reports, Vulnerabilities, Notifications and Alerts, and Security Playbook and Response Automation.

Database decisions still required: service database ownership, identifier types, required fields, uniqueness constraints, foreign-key boundaries, deletion policy, migrations, and transaction boundaries. User ownership and incident assignment need explicit reference-validation rules.

Proposed conventions for review: SQLAlchemy persistence, Pydantic validation, secrets from environment, password hashing using Argon2, signed JWTs, and server-side role checks. Confirm token claims, algorithm, expiry, error format, pagination, status enums, lifecycle transitions, and API authentication between services against the assignment. Notification and audit failure/retry behavior must be agreed with teammates; neither integration exists yet.


## Required relational design (Database Design Requirements)

```mermaid
erDiagram
    USERS ||--o{ ASSETS : owns
    USERS ||--o{ INCIDENTS : reports
    USERS o|--o{ INCIDENTS : assigned_analyst
    ASSETS o|--o{ INCIDENTS : affected_asset
    INCIDENTS ||--o{ INVESTIGATION_NOTES : contains
    USERS ||--o{ INVESTIGATION_NOTES : authors
    USERS ||--o{ LOGS : generates
    ASSETS ||--o{ VULNERABILITIES : contains
    USERS ||--o{ NOTIFICATIONS : receives
    USERS ||--o{ PLAYBOOKS : creates
    PLAYBOOKS ||--o{ RESPONSE_ACTIONS : contains
    USERS o|--o{ RESPONSE_ACTIONS : assigned_to
```

Every entity needs a primary key; each relationship needs a corresponding foreign key as required by the assignment. Optional incident asset and analyst links reflect initial lifecycle planning; confirm asset nullability before implementation. A shared PostgreSQL database with service-owned tables is a proposed way to satisfy physical foreign keys while keeping API-based service interactions; this is not yet configured. Reports derive from existing records and have no required standalone table in the assignment.

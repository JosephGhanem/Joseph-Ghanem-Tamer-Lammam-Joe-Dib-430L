# Integration contracts for the group

Tamer now implements Threat Intelligence, Security Audit Logging, and Reports under `/Tamer-Lammam`. The audit payload contract below has been verified against actual running services, including empty descriptions and unknown actors. Set `AUDIT_URL=http://127.0.0.1:8005/Tamer-Lammam/logs` for local delivery. Reports use the existing public list APIs with an authorized token and full pagination. Joe’s vulnerability, notification, and playbook APIs are implemented. Reports read `GET /Joe-Dib/vulnerabilities` at port 8007 with the authorized bearer token and `limit`/`offset` pagination. See [Tamer’s implementation notes](tamer-implementation.md) for integration verification and the remaining instructor role-policy question.

## Identity and internal requests

Public services accept signed HS256 JWTs with required sub, exp, iat, iss, and aud. `sub` is the user ID, issuer defaults to `joseph-security-platform`, audience to `security-services`. Only Users issues tokens. Assets and Incidents send the token in an Authorization header to Users for a fresh account/role check. Tokens are never sent as query parameters. Suspended, inactive, and deleted accounts fail subsequent authentication; role changes affect existing tokens immediately.

Internal endpoints require `X-Service-Key: <SERVICE_SECRET>` and are excluded from public OpenAPI. The key is generated in `.env`; exchange it through a private channel, never a commit. This is a trusted development network contract, not a multi-tenant credential system.

| Method | Identity base URL + path | Response |
| --- | --- | --- |
| GET | `/Joseph-Ghanem/internal/identity` | id, role, account_status; also requires the user's bearer token |
| GET | `/Joseph-Ghanem/internal/users/{id}` | id, role, account_status; 404 if missing |
| GET | Assets `/Joseph-Ghanem/internal/assets/{id}` | id; 404 if missing |
| GET | Incidents `/Joseph-Ghanem/internal/assets/{id}/access?analyst_id=...` | allowed boolean |
| GET | Incidents `/Joseph-Ghanem/internal/related-assets?analyst_id=...` | asset_ids array |

Public clients must not receive the service key. Ordinary employees cannot use an internal endpoint to inspect assets. Failed identity authentication returns 401, insufficient domain permissions return 403, missing related records return 404, and service outages return 503. The client timeout defaults to three seconds. Dependent writes fail before committing domain changes if required identity/reference validation cannot be completed.

## Audit delivery

Set AUDIT_URL to the full external create-log endpoint, including the responsible teammate's route prefix. Worker request:

```http
POST <AUDIT_URL>
X-Service-Key: <private shared service key>
Idempotency-Key: joseph-<outbox event ID>
Content-Type: application/json
```

```json
{
  "user_id": 1,
  "action": "incident_assigned",
  "description": "Incident 7 assigned to analyst 2",
  "timestamp": "2026-10-15T10:00:00+00:00",
  "severity": "Information",
  "related_service": "incidents"
}
```

This is an illustrative contract, not a claimed execution result. user_id may be null for failed login with an unknown identity or public permission violation. Audit severities are Information, Warning, Error, Critical. Payloads exclude passwords, password hashes, tokens, and service keys. The audit service must retain original records, authorize service writes, and deduplicate retry keys. Joseph records writes, login success/failure, and permission denials; it does not implement audit search/storage APIs.

## Assignment notifications

Set NOTIFICATION_URL to the complete external create-notification endpoint. Headers match the audit contract.

```json
{
  "user_id": 2,
  "title": "Incident assignment",
  "message": "Incident 7 has been assigned to you.",
  "notification_type": "Incident Assignment",
  "severity": "Medium"
}
```

A changed analyst assignment produces an audit event and one notification in the same database transaction. Repeating the same assignment produces no duplicate event. The notification service owns unread/read state and creation dates. No user-supplied reporter/analyst IDs are trusted without role/ownership validation.

## Delivery and failure behavior

Run `python -m scripts.deliver_events` periodically. Blank URLs keep events queued and are counted as unconfigured. Configured targets receive JSON POST requests; any non-2xx response or network failure keeps the event pending with attempt count and a safe error summary. A configured target is not blocked by a different unconfigured target. Successful delivery sets delivered_at. A crash after external acceptance but before local commit may retry: consumers must implement idempotency. `scripts.tamer_audit_worker` schedules delivery once per second when launched; the one-shot delivery function has no exponential backoff, dead-letter queues, or credential rotation.

## Other interfaces to agree

- Vulnerabilities: teammate records reference assets.id; asset details can be validated through the internal asset API. The actual paginated endpoint is GET `/Joe-Dib/vulnerabilities`; reports consume its id, severity, and status fields.
- Reports: use authorized APIs for users/assets/incidents and paginate. Large exports need a separate agreed contract.
- Threat intelligence: categories/indicators remain owned by that service; no unrequested threat APIs are created.
- Playbooks: reference users through identity lookup and agree incident-to-action links before adding cross-service writes.
- Shared PostgreSQL migrations: merge schema changes sequentially and preserve current foreign keys. Teammates should avoid editing Joseph's tables directly.

## Repository map and layout

The project is organized around nine services, with separate service-level build, test and packaging workflows.

| Area | Contents |
|---|---|
| `services/` | Nine Python service implementations, with service-specific build configurations and Makefiles. |
| `services/users_identity/` | Users and Identity |
| `services/assets/` | Asset Management |
| `services/incidents/` | Incident Management |
| `services/threat_intelligence/` | Threat Intelligence |
| `services/audit_logging/` | Security Audit Logging |
| `services/security_reports/` | Security Reports |
| `services/vulnerabilities/` | Vulnerability Management |
| `services/notifications/` | Notification and Alert Management |
| `services/playbooks/` | Security Playbook and Response Automation |
| `tests/` | Automated service and integration tests. |
| `scripts/` | Test runners and Sprint II verification scripts. |
| `docs/evidence/` | Build, testing, profiling, deployment and HTTP evidence. |
| `requirements.lock.txt` | Locked Python runtime dependencies. |

The `sprint1-final` tag identifies the Sprint I baseline, while `sprint2` contains the integrated Sprint II work. Docker Compose coordinates the services, PostgreSQL, the migration step and persistent database storage.

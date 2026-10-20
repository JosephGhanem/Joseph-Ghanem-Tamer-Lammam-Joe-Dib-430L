# Authorization decisions for the personal project

The supplied reference contains conflicting general role descriptions, service permission matrices and endpoint prose. The following explicit interpretations describe the implemented behavior and its tests. They resolve the personal project's baseline; they are not a claim that an external reviewer approved an interpretation.

| Ambiguity | Applied rule | Reason |
| --- | --- | --- |
| Incident list matrix excludes analysts/employees, but general role descriptions permit viewing assigned/submitted incidents | Analysts list only assigned incidents; employees list only their submitted incidents; administrators/auditors see all | Supports the expressly described workflows without exposing other users' incidents |
| General auditor role is read-only across threats, but the threat search matrix excludes auditors | Auditors may list/retrieve threats; searching is limited to administrators/analysts | Follows the more specific service matrix selected during Tamer's implementation |
| General analyst descriptions do not list log search, but its service matrix permits it | Analysts can retrieve specific logs and search logs; they cannot list all logs, retrieve another user's complete log history, or delete logs | Follows the service-specific matrix selected during Tamer's implementation |
| Add-response-action prose mentions administrators while the playbook matrix also permits analysts | Administrators and analysts can add actions; analysts update actions assigned to themselves | Follows the explicit service matrix and investigation workflow |
| Incident affected-asset relationship is described as optional, but creation fields require it | Incident creation requires an existing asset | Follows the required creation fields |

User deletion preserves physical relationships. Unreferenced users can be deleted by administrators. Once immutable audit records, notifications, owned assets or other required references exist, deletion returns HTTP 409. The collection's public-demo cleanup accepts 204 before asynchronous reference creation or 409 after delivery; a separate deterministic case proves successful unreferenced-user deletion.

Authentication failures generate a credential-free `authentication_rejected` outbox event at each rejecting service boundary. Failed login retains its single, more specific `login_failed` event. Role/ownership denials retain `permission_denied`. The same request can be rejected at the internal identity boundary and the calling service boundary; these represent distinct service events, not a replay of one delivery.

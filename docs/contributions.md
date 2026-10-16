# Team ownership and AI assistance

This is a personal group project. The provided Sprint 1 document supplies the functional baseline; the current work is not represented as a university submission.

| Member | GitHub | Branch | Ownership / implementation status |
| --- | --- | --- | --- |
| Joseph Ghanem | JosephGhanem | joseph-services | Users and Identity, Assets, Incidents; implementation generated with Codex assistance and verified locally |
| Tamer Lammam | Tamlam10 | tamer-services | Threat Intelligence, Audit Logging, Security Reports: AI-assisted draft, all 18 handlers; 17 successful live endpoints, vulnerability source pending Joe; student review/adaptation and demonstration pending |
| Joe Dib | Djoe2490 | joe-services | Three of the other six services; exact allocation to be agreed with the team |

Codex authored the scaffold, Joseph's three service implementations, tests, migrations, scripts, and technical documentation at Joseph's request. Commits use the configured Joseph account; they do not claim unaided authorship. No teammate implementation or contribution history has been fabricated. Teammates must push their own work on their branches.

Write-access invitations were sent to both teammates. Tamer's authenticated account and push permission were verified. Tamer's audit integration with Joseph's outbox is verified locally; Joe's integrations remain pending.

Tamer explicitly selected guided implementation on October 16, 2026. Codex drafted his service requirements guide, isolated Docker development setup, IP-validation teaching example and checks, learning Postman collection, and handoff notes. These are AI-assisted learning materials, not a claim that Tamer independently implemented three completed services. Joseph's existing commits and evidence retain their original authorship and are not Tamer's execution evidence.

At Tamer's request, Codex also captured four real Swagger executions of the learning example in his running local environment. The capture script, screenshots, captions, and response manifest are under `scripts/capture_tamer_practice.py` and `docs/evidence/tamer-learning/`. These show only the teaching example, not completed assignment APIs or Postman desktop execution.

Tamer subsequently requested implementation of his assigned part and selected bare-domain plus MD5/SHA-1/SHA-256 indicator validation and the service-specific search permission matrices. Codex authored the three service implementations, three migrations, tests, API/Postman exports, automatic delivery launcher, report-review sections, and execution tooling. Verification includes 97 tests, 60 live Newman requests, 25 real Swagger cases, database/report reconciliation, and actual mandatory event delivery. The vulnerability source remains unavailable and is reported as 503. These are AI-assisted changes for Tamer to review, adapt, and demonstrate under the assignment rules; no independent student authorship or submission readiness is claimed.

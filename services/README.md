# Services

Joseph owns Users and Identity, Assets, and Incidents. Tamer owns Threat Intelligence, Audit Logging, and Reports; these are implemented as independent FastAPI applications with documented validation and permissions. Joe's Vulnerabilities, Notifications, and Playbooks are now implemented and integrated on this branch. Tamer’s vulnerability report reads Joe’s live API. See `docs/integration-contracts.md` and `docs/tamer-implementation.md` for handoff contracts and actual verification scope.

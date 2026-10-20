# Tests

Tamer's Docker development setup uses `.venv/bin/python -m scripts.run_tamer_tests`, which supplies private local connection settings to the same disposable-database runner. The suite includes the three Tamer services, real PostgreSQL uniqueness/immutability, role matrices, retry concurrency, and report source contracts. Test fixtures are explicitly simulated; separate Newman/browser/runtime evidence exercises the running services.

Run `python -m scripts.run_tests` to create a disposable PostgreSQL database, migrate it, execute the regression suite, check downgrade/re-upgrade, and remove the disposable database. The suite refuses an unspecified test database. Development records are not truncated. Integration transport tests use explicit mocks; the live smoke script and Newman collection separately exercise real HTTP.

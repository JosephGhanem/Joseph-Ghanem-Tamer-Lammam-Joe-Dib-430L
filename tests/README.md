# Tests

Run `python -m scripts.run_tests` to create a disposable PostgreSQL database, migrate it, execute the regression suite, check downgrade/re-upgrade, and remove the disposable database. The suite refuses an unspecified test database. Development records are not truncated. Integration transport tests use explicit mocks; the live smoke script and Newman collection separately exercise real HTTP.

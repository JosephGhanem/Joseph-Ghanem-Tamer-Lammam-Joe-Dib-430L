# Understanding user registration (Joseph Ghanem)

The implementation is in `services/users_identity/main.py`; request/response models are in `shared/schemas.py` and persistence in `shared/models.py`.

1. Pydantic rejects missing fields, invalid email/username/password, unexpected fields, and unsupported roles. Username/email are normalized to lowercase.
2. Public registration can create only a regular employee. An authenticated administrator can create privileged accounts. Other authenticated roles cannot register accounts on behalf of others.
3. Argon2 hashes the password. The hash, never plaintext, is stored in users.password_hash. UserView excludes both password and hash from API responses.
4. The database enforces unique usernames/emails even if two requests arrive simultaneously. Integrity conflicts roll back and return 409.
5. The user and audit outbox event commit together. API success does not imply that the external audit service has received the event.
6. Login verifies the hash, checks the account is Active, updates last_login_at, and issues an expiring JWT. Unknown usernames still perform a dummy hash verification. Generic login errors do not reveal whether an account exists.

Test coverage includes registration, duplicate username/email, invalid fields, privilege escalation, login by email/username, inactive and suspended accounts, and role revocation on existing tokens. Real Postman collection execution and HTTP smoke tests are recorded separately in the verification report.

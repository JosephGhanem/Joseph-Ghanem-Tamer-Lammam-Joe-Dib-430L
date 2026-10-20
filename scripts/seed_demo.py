"""Create synthetic demo accounts with random local-only credentials."""
import json
import os
import secrets
from pathlib import Path
from sqlalchemy import select
from shared.db import SessionLocal
from shared.events import audit
from shared.models import Role, User
from shared.security import passwords

ROOT = Path(__file__).resolve().parents[1]


def save_private(path, content):
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, 'w') as handle:
        handle.write(content)


def main():
    directory = ROOT / '_local'
    directory.mkdir(mode=0o700, exist_ok=True)
    output = directory / 'demo-credentials.json'
    if output.exists():
        print('Local demo credentials already exist; no accounts were changed.')
        return
    accounts = {}
    with SessionLocal() as db:
        for key, role in [('admin', Role.ADMIN), ('analyst', Role.ANALYST), ('employee', Role.EMPLOYEE), ('auditor', Role.AUDITOR)]:
            username = 'demo_'+key
            if db.scalar(select(User.id).where(User.username == username)):
                raise SystemExit('Demo account exists without local credential file; no accounts were committed.')
            password = secrets.token_urlsafe(24)+'Aa1!'
            user = User(full_name='Demo '+key.title(), username=username, email=username+'@example.com', password_hash=passwords.hash(password), department='Demo', role=role.value)
            db.add(user)
            db.flush()
            accounts[key] = {'username': username, 'password': password, 'id': user.id}
            audit(db, 'users', 'demo_account_created', user.id)
        # Save before commit so a filesystem failure does not leave inaccessible accounts.
        save_private(output, json.dumps(accounts, indent=2)+'\n')
        try:
            db.commit()
        except Exception:
            output.unlink()
            raise
    values = [{'key':'run_id', 'value':'', 'enabled':True}]
    for role, account in accounts.items():
        values += [{'key': role+'_username', 'value':account['username'], 'enabled':True}, {'key':role+'_password','value':account['password'],'type':'secret','enabled':True}, {'key':role+'_id','value':str(account['id']),'enabled':True}]
    save_private(directory / 'postman.environment.json', json.dumps({'name':'Joseph local demo (private credentials)', 'values':values, '_postman_variable_scope':'environment'}, indent=2)+'\n')
    print('Created four synthetic demo accounts. Credentials and Postman environment are in ignored _local/ with owner-only permissions.')


if __name__ == '__main__':
    main()

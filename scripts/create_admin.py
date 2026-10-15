"""Run with python -m scripts.create_admin; password input is hidden."""
from getpass import getpass
from sqlalchemy import select
from pydantic import ValidationError
from shared.db import SessionLocal
from shared.events import audit
from shared.models import Role, User
from shared.schemas import Register
from shared.security import passwords


def main():
    try:
        body = Register(full_name=input('Full name: '), username=input('Username: '), email=input('Email: '), department=input('Department: '), password=getpass('Password (12+ chars, upper/lower/digit/symbol): '), role=Role.ADMIN)
    except ValidationError as exc:
        for error in exc.errors():
            print(f'{error["loc"][0]}: {error["msg"]}')
        raise SystemExit(1)
    with SessionLocal() as db:
        if db.scalar(select(User.id).where(User.role == Role.ADMIN)):
            raise SystemExit('An administrator already exists. Use the authenticated registration API.')
        user = User(**body.model_dump(mode='json', exclude={'password'}), password_hash=passwords.hash(body.password))
        db.add(user)
        db.flush()
        audit(db, 'users', 'administrator_bootstrapped', user.id)
        db.commit()
        print(f'Created administrator {user.username}. No password was printed or saved in source.')


if __name__ == '__main__':
    main()

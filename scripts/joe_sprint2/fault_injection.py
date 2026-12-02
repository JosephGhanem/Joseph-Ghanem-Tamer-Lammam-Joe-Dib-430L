"""Isolated HTTP 500 controls for evidence. Never run as a service deployment."""
from fastapi import FastAPI

from services.notifications.main import app as notifications
from services.playbooks.main import app as playbooks
from services.vulnerabilities.main import app as vulnerabilities
from shared.db import get_db


def fail():
    raise RuntimeError('Controlled Sprint II fixture exception')


app = FastAPI()
for name, service in [('vulnerabilities', vulnerabilities), ('notifications', notifications), ('playbooks', playbooks)]:
    service.dependency_overrides[get_db] = fail
    app.mount('/' + name, service)

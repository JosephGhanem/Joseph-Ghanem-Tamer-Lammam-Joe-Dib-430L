"""Disposable Newman fixture for the three services' unexpected-error handlers.

Run only in the isolated Docker verification network. This file is excluded
from the runtime images, and the fixture listens on an unpublished port.
"""
from fastapi import FastAPI

from services.audit_logging.main import app as audit
from services.security_reports.main import app as reports
from services.threat_intelligence.main import app as threats
from shared.db import get_db


def fail():
    raise RuntimeError('Controlled Sprint II fixture exception')


app = FastAPI()
for name, service in [('threats', threats), ('audit', audit), ('reports', reports)]:
    service.dependency_overrides[get_db] = fail
    app.mount('/' + name, service)

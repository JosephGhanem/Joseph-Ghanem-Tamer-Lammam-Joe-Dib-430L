"""Tamer service setup using the team's authentication and error conventions."""
from shared.app import application as shared_application

PREFIX = '/Tamer-Lammam'


def application(service, title):
    return shared_application(service, 'Tamer Lammam — ' + title, prefix=PREFIX, validation_status=400)

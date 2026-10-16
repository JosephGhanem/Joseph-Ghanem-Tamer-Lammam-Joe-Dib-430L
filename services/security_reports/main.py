from collections import Counter
from datetime import datetime

from fastapi import Depends, HTTPException, Request
from pydantic import ValidationError

from services.audit_logging.schemas import LogView
from services.security_reports.data import records
from services.security_reports.schemas import ActivityReport, AssetReport, IncidentReport, Summary, ThreatReport, VulnerabilityReport
from services.tamer_common import PREFIX, application
from services.threat_intelligence.schemas import ThreatView
from shared.auth import require
from shared.models import Role, now
from shared.security import bearer

app = application('reports', 'Security Reports')
BASE = PREFIX + '/reports'
authorized = require(Role.ADMIN, Role.AUDITOR)


def groups(rows, key):
    return dict(sorted(Counter(row[key] for row in rows).items()))


def recent(rows, schema, field):
    try:
        validated = [schema.model_validate(row) for row in rows]
        if any(getattr(row, field).tzinfo is None for row in validated):
            raise ValueError('Source timestamps must include a timezone')
        return sorted(validated, key=lambda row: (getattr(row, field), row.id), reverse=True)[:10]
    except (ValidationError, ValueError, TypeError):
        raise HTTPException(503, 'Report source returned invalid records or timestamps')


@app.get(BASE + '/summary', response_model=Summary, tags=['Reports'], summary='Summarize users, assets, incidents, threats, and recent activity')
def summary(request: Request, actor=Depends(authorized)):
    token = bearer(request)
    users = records('users', token)
    assets = records('assets', token)
    incidents = records('incidents', token)
    threats = records('threats', token)
    logs = records('logs', token)
    return Summary(generated_at=now(), users=len(users), assets=len(assets), incidents=len(incidents),
                   open_incidents=sum(row['status'] == 'Open' for row in incidents), threats=len(threats),
                   critical_threats=sum(row['severity'] == 'Critical' for row in threats),
                   recent_activities=recent(logs, LogView, 'timestamp'))


@app.get(BASE + '/incidents', response_model=IncidentReport, tags=['Reports'], summary='Count incidents by severity and status')
def incidents(request: Request, actor=Depends(authorized)):
    rows = records('incidents', bearer(request))
    return IncidentReport(generated_at=now(), total_incidents=len(rows), by_severity=groups(rows, 'severity'), by_status=groups(rows, 'status'))


@app.get(BASE + '/assets', response_model=AssetReport, tags=['Reports'], summary='Count assets by type and criticality')
def assets(request: Request, actor=Depends(authorized)):
    rows = records('assets', bearer(request))
    return AssetReport(generated_at=now(), total_assets=len(rows), critical_assets=sum(row['criticality'] == 'Critical' for row in rows), by_type=groups(rows, 'asset_type'))


@app.get(BASE + '/threats', response_model=ThreatReport, tags=['Reports'], summary='Count threats by type and severity; include ten most recent')
def threats(request: Request, actor=Depends(authorized)):
    rows = records('threats', bearer(request))
    return ThreatReport(generated_at=now(), total_threats=len(rows), by_severity=groups(rows, 'severity'), by_type=groups(rows, 'threat_type'), recent_threats=recent(rows, ThreatView, 'date_added'))


@app.get(BASE + '/vulnerabilities', response_model=VulnerabilityReport, tags=['Reports'], summary='Count actual vulnerabilities; fail explicitly if source is unavailable')
def vulnerabilities(request: Request, actor=Depends(authorized)):
    rows = records('vulnerabilities', bearer(request))
    return VulnerabilityReport(generated_at=now(), total_vulnerabilities=len(rows), by_severity=groups(rows, 'severity'),
                               by_status=groups(rows, 'status'), critical_vulnerabilities=sum(row['severity'] == 'Critical' for row in rows))


@app.get(BASE + '/activity', response_model=ActivityReport, tags=['Reports'], summary='Summarize actual audit actions and successful/failed login attempts')
def activity(request: Request, actor=Depends(authorized)):
    rows = records('logs', bearer(request))
    counts = Counter(row['action'] for row in rows)
    return ActivityReport(generated_at=now(), total_activities=len(rows),
                          login_attempts=counts['login_succeeded'] + counts['login_failed'],
                          successful_login_attempts=counts['login_succeeded'], failed_login_attempts=counts['login_failed'],
                          most_performed_actions=[{'action': name, 'count': count} for name, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:10]])

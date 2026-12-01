from collections import Counter
from datetime import date
from hashlib import sha256
from heapq import nlargest

from fastapi import Depends, HTTPException, Request, Response
from pydantic import ValidationError

from services.audit_logging.schemas import LogView
from services.security_reports.data import records, report_cache, report_settings, threat_trend
from services.security_reports.schemas import ActivityReport, AssetReport, IncidentReport, Summary, ThreatReport, VulnerabilityReport
from services.tamer_common import PREFIX, application
from services.threat_intelligence.analytics import SeverityTrend, validate_range
from services.threat_intelligence.models import ThreatRevision
from services.threat_intelligence.schemas import ThreatView
from shared.auth import require
from shared.db import get_db
from shared.models import Role, now
from shared.security import bearer

app = application('reports', 'Security Reports')
BASE = PREFIX + '/reports'
authorized = require(Role.ADMIN, Role.AUDITOR)


def groups(rows, key):
    return dict(sorted(Counter(row[key] for row in rows).items()))


def recent(rows, schema, field):
    def sort_key(row):
        stamp = getattr(row, field)
        if stamp.tzinfo is None:
            raise ValueError('Source timestamps must include a timezone')
        return stamp, row.id

    try:
        return nlargest(10, (schema.model_validate(row) for row in rows), key=sort_key)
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
def threats(request: Request, response: Response, actor=Depends(authorized), db=Depends(get_db)):
    token = bearer(request)
    cfg = report_settings()
    response.headers['Cache-Control'] = 'private, no-store'
    if not cfg.report_cache_ttl:
        response.headers['X-Report-Cache'] = 'BYPASS'
        return threat_report(token)
    revision = db.get(ThreatRevision, 1)
    key = (cfg.threats_url, sha256(token.encode()).digest(), revision.revision if revision else 0)
    cache = report_cache(cfg.report_cache_ttl)
    result = cache.get(key)
    response.headers['X-Report-Cache'] = 'HIT' if result is not None else 'MISS'
    if result is None:
        result = threat_report(token)
        cache.put(key, result)
    return result


def threat_report(token):
    rows = records('threats', token)
    return ThreatReport(generated_at=now(), total_threats=len(rows), by_severity=groups(rows, 'severity'), by_type=groups(rows, 'threat_type'), recent_threats=recent(rows, ThreatView, 'date_added'))


@app.get(BASE + '/analytics/threat-severity-trend', response_model=SeverityTrend, tags=['Analytics'])
def trend(request: Request, start: date, end: date, actor=Depends(authorized)):
    validate_range(start, end)
    return threat_trend(bearer(request), start, end)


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

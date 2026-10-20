from datetime import datetime

from pydantic import BaseModel

from services.audit_logging.schemas import LogView
from services.threat_intelligence.schemas import ThreatView


class Report(BaseModel):
    generated_at: datetime


class Summary(Report):
    users: int
    assets: int
    incidents: int
    open_incidents: int
    threats: int
    critical_threats: int
    recent_activities: list[LogView]


class IncidentReport(Report):
    total_incidents: int
    by_severity: dict[str, int]
    by_status: dict[str, int]


class AssetReport(Report):
    total_assets: int
    critical_assets: int
    by_type: dict[str, int]


class ThreatReport(Report):
    total_threats: int
    by_severity: dict[str, int]
    by_type: dict[str, int]
    recent_threats: list[ThreatView]


class VulnerabilityReport(Report):
    total_vulnerabilities: int
    by_severity: dict[str, int]
    by_status: dict[str, int]
    critical_vulnerabilities: int


class ActionCount(BaseModel):
    action: str
    count: int


class ActivityReport(Report):
    total_activities: int
    login_attempts: int
    successful_login_attempts: int
    failed_login_attempts: int
    most_performed_actions: list[ActionCount]

from datetime import date, datetime, time, timezone

from fastapi import HTTPException
from pydantic import BaseModel
from sqlalchemy import Date, cast, func, select

from services.threat_intelligence.models import Threat
from shared.models import Criticality


class SeverityCount(BaseModel):
    day: date
    severity: Criticality
    count: int


class SeverityTrend(BaseModel):
    start: date
    end: date
    total: int
    counts: list[SeverityCount]


def validate_range(start: date, end: date):
    if not 1 <= (end - start).days <= 366:
        raise HTTPException(400, 'End must be 1 to 366 days after start')


def severity_trend(db, start: date, end: date):
    validate_range(start, end)
    lower = datetime.combine(start, time.min, timezone.utc)
    upper = datetime.combine(end, time.min, timezone.utc)
    day = cast(func.timezone('UTC', Threat.date_added), Date)
    count = func.count(Threat.id)
    query = (select(day, Threat.severity, count)
             .where(Threat.date_added >= lower, Threat.date_added < upper)
             .group_by(day, Threat.severity)
             .order_by(day, Threat.severity))
    counts = [SeverityCount(day=bucket, severity=severity, count=total)
              for bucket, severity, total in db.execute(query)]
    return SeverityTrend(start=start, end=end, total=sum(item.count for item in counts), counts=counts)

from datetime import datetime
from enum import Enum
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from decimal import Decimal
from shared.models import Base, now


class VulnerabilityStatus(str, Enum):
    OPEN = 'Open'
    INVESTIGATING = 'Under Investigation'
    PROGRESS = 'In Progress'
    RESOLVED = 'Resolved'
    CLOSED = 'Closed'


class Vulnerability(Base):
    __tablename__ = 'vulnerabilities'
    __table_args__ = (
        Index('ix_vulnerabilities_severity_id', 'severity', 'id'),
        CheckConstraint('cvss_score >= 0 AND cvss_score <= 10', name='vulnerability_cvss'),
        CheckConstraint("severity IN ('Low','Medium','High','Critical')", name='vulnerability_severity'),
        CheckConstraint("status IN ('Open','Under Investigation','In Progress','Resolved','Closed')", name='vulnerability_status'),
        CheckConstraint("(status IN ('Resolved','Closed')) = (resolved_at IS NOT NULL)", name='vulnerability_resolution'),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    cve_identifier: Mapped[str] = mapped_column(String(40), index=True)
    cvss_score: Mapped[Decimal] = mapped_column(Numeric(3, 1))
    severity: Mapped[str] = mapped_column(String(15), index=True)
    asset_id: Mapped[int] = mapped_column(ForeignKey('assets.id', ondelete='RESTRICT'), index=True)
    discovery_source: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(25), default='Open', index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

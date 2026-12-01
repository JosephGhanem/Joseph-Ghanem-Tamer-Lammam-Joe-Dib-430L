from datetime import datetime
from enum import Enum

from sqlalchemy import BigInteger, CheckConstraint, DateTime, Index, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from shared.models import Base, now


class ThreatType(str, Enum):
    IP = 'IP Address'
    DOMAIN = 'Domain'
    HASH = 'File Hash'
    MALWARE = 'Malware Signature'
    OTHER = 'Other indicators'


class Threat(Base):
    __tablename__ = 'threats'
    __table_args__ = (
        Index('ix_threats_severity_id', 'severity', 'id'),
        UniqueConstraint('threat_type', 'threat_value', name='uq_threat_indicator'),
        CheckConstraint("threat_type IN ('IP Address','Domain','File Hash','Malware Signature','Other indicators')", name='threat_type'),
        CheckConstraint("severity IN ('Low','Medium','High','Critical')", name='threat_severity'),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    threat_type: Mapped[str] = mapped_column(String(30))
    threat_value: Mapped[str] = mapped_column(String(512))
    description: Mapped[str] = mapped_column(Text)
    severity: Mapped[str] = mapped_column(String(15), index=True)
    source: Mapped[str] = mapped_column(String(255))
    date_added: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)


class ThreatRevision(Base):
    __tablename__ = 'threat_revision'
    id: Mapped[int] = mapped_column(primary_key=True)
    revision: Mapped[int] = mapped_column(BigInteger)

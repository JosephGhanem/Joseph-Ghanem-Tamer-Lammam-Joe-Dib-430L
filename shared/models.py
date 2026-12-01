from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def now():
    return datetime.now(timezone.utc)


class Role(str, Enum):
    ADMIN = 'Security Administrator'
    ANALYST = 'Security Analyst'
    EMPLOYEE = 'Regular Employee/User'
    AUDITOR = 'Auditor'


class AccountStatus(str, Enum):
    ACTIVE = 'Active'
    INACTIVE = 'Inactive'
    SUSPENDED = 'Suspended'


class Criticality(str, Enum):
    LOW = 'Low'
    MEDIUM = 'Medium'
    HIGH = 'High'
    CRITICAL = 'Critical'


class AssetStatus(str, Enum):
    ACTIVE = 'Active'
    INACTIVE = 'Inactive'
    MAINTENANCE = 'Under Maintenance'


class IncidentStatus(str, Enum):
    OPEN = 'Open'
    INVESTIGATING = 'Under Investigation'
    MITIGATED = 'Mitigated'
    RESOLVED = 'Resolved'
    CLOSED = 'Closed'


class AssetType(str, Enum):
    SERVER = 'Server'
    WORKSTATION = 'Workstation'
    DATABASE = 'Database'
    APPLICATION = 'Application'
    NETWORK = 'Network Device'
    CLOUD = 'Cloud Resource'


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = 'users'
    __table_args__ = (
        CheckConstraint("role IN ('Security Administrator','Security Analyst','Regular Employee/User','Auditor')", name='user_role'),
        CheckConstraint("account_status IN ('Active','Inactive','Suspended')", name='user_status'),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(150))
    username: Mapped[str] = mapped_column(String(50), unique=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    department: Mapped[str] = mapped_column(String(100))
    role: Mapped[str] = mapped_column(String(30), default=Role.EMPLOYEE.value)
    account_status: Mapped[str] = mapped_column(String(20), default='Active')
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class Asset(Base):
    __tablename__ = 'assets'
    __table_args__ = (
        CheckConstraint("criticality IN ('Low','Medium','High','Critical')", name='asset_criticality'),
        CheckConstraint("status IN ('Active','Inactive','Under Maintenance')", name='asset_status'),
        CheckConstraint("asset_type IN ('Server','Workstation','Database','Application','Network Device','Cloud Resource')", name='asset_type'),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), index=True)
    asset_type: Mapped[str] = mapped_column(String(30))
    ip_address: Mapped[str] = mapped_column(String(45), index=True)
    operating_system: Mapped[Optional[str]] = mapped_column(String(100))
    department: Mapped[str] = mapped_column(String(100), index=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='RESTRICT'))
    location: Mapped[Optional[str]] = mapped_column(String(200))
    criticality: Mapped[str] = mapped_column(String(15), index=True)
    status: Mapped[str] = mapped_column(String(25), default='Active')


class AssetHistory(Base):
    __tablename__ = 'asset_history'
    id: Mapped[int] = mapped_column(primary_key=True)
    # Keep history after removal without preventing asset deletion.
    __table_args__ = (Index('ix_asset_history_asset_id_id', 'asset_id', 'id'),)
    asset_id: Mapped[int] = mapped_column(index=True)
    actor_id: Mapped[Optional[int]] = mapped_column(ForeignKey('users.id', ondelete='SET NULL'))
    action: Mapped[str] = mapped_column(String(20))
    snapshot: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class Incident(Base):
    __tablename__ = 'incidents'
    __table_args__ = (
        CheckConstraint("severity IN ('Low','Medium','High','Critical')", name='incident_severity'),
        CheckConstraint("status IN ('Open','Under Investigation','Mitigated','Resolved','Closed')", name='incident_status'),
        Index('ix_incidents_analyst_asset', 'assigned_analyst_id', 'asset_id'),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(100))
    severity: Mapped[str] = mapped_column(String(15))
    reporter_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='RESTRICT'), index=True)
    asset_id: Mapped[int] = mapped_column(ForeignKey('assets.id', ondelete='RESTRICT'), index=True)
    assigned_analyst_id: Mapped[Optional[int]] = mapped_column(ForeignKey('users.id', ondelete='RESTRICT'), index=True)
    status: Mapped[str] = mapped_column(String(25), default='Open')
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class InvestigationNote(Base):
    __tablename__ = 'investigation_notes'
    id: Mapped[int] = mapped_column(primary_key=True)
    incident_id: Mapped[int] = mapped_column(ForeignKey('incidents.id', ondelete='RESTRICT'), index=True)
    analyst_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='RESTRICT'))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class OutboxEvent(Base):
    __tablename__ = 'integration_outbox'
    id: Mapped[int] = mapped_column(primary_key=True)
    target: Mapped[str] = mapped_column(String(20))
    source_service: Mapped[str] = mapped_column(String(30), index=True)
    payload: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    delivered_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    last_error: Mapped[Optional[str]] = mapped_column(String(200))
    __table_args__ = (Index('outbox_pending', 'delivered_at', 'target'),)

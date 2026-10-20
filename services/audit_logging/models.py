from datetime import datetime
from enum import Enum

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from shared.models import Base, now


class LogSeverity(str, Enum):
    INFO = 'Information'
    WARNING = 'Warning'
    ERROR = 'Error'
    CRITICAL = 'Critical'


class AuditLog(Base):
    __tablename__ = 'logs'
    __table_args__ = (CheckConstraint("severity IN ('Information','Warning','Error','Critical')", name='log_severity'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    # Unknown actors (e.g. an unknown login name) have no user ID. RESTRICT
    # preserves known actors instead of mutating original records on deletion.
    user_id: Mapped[int | None] = mapped_column(ForeignKey('users.id', ondelete='RESTRICT'), index=True)
    original_user_id: Mapped[int | None] = mapped_column(index=True)
    action: Mapped[str] = mapped_column(String(100), index=True)
    description: Mapped[str] = mapped_column(Text)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)
    severity: Mapped[str] = mapped_column(String(15), index=True)
    related_service: Mapped[str] = mapped_column(String(60), index=True)


class AuditReceipt(Base):
    """Durable retry receipt retained even after administrator log deletion."""
    __tablename__ = 'audit_receipts'
    key: Mapped[str] = mapped_column(String(200), primary_key=True)
    payload_hash: Mapped[str] = mapped_column(String(64))
    # Deliberately no FK: deleting a log must not forget its delivery receipt.
    log_id: Mapped[int] = mapped_column()

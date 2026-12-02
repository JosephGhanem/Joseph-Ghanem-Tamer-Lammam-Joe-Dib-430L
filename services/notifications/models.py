from datetime import datetime
from enum import Enum
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from shared.models import Base, now


class NotificationType(str, Enum):
    INCIDENT = 'Incident Assignment'
    SECURITY = 'Security Alert'
    SYSTEM = 'System Notification'
    THREAT = 'Threat Alert'
    VULNERABILITY = 'Vulnerability Alert'


class NotificationStatus(str, Enum):
    UNREAD = 'Unread'
    READ = 'Read'


class Notification(Base):
    __tablename__ = 'notifications'
    __table_args__ = (
        Index('ix_notifications_user_id_id', 'user_id', 'id'),
        CheckConstraint("notification_type IN ('Incident Assignment','Security Alert','System Notification','Threat Alert','Vulnerability Alert')", name='notification_type'),
        CheckConstraint("severity IN ('Low','Medium','High','Critical')", name='notification_severity'),
        CheckConstraint("status IN ('Unread','Read')", name='notification_status'),
        CheckConstraint("(status = 'Read') = (read_at IS NOT NULL)", name='notification_read_date'),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='RESTRICT'), index=True)
    title: Mapped[str] = mapped_column(String(200))
    message: Mapped[str] = mapped_column(Text)
    notification_type: Mapped[str] = mapped_column(String(30), index=True)
    severity: Mapped[str] = mapped_column(String(15), index=True)
    status: Mapped[str] = mapped_column(String(10), default='Unread', index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class NotificationReceipt(Base):
    __tablename__ = 'notification_receipts'
    key: Mapped[str] = mapped_column(String(200), primary_key=True)
    payload_hash: Mapped[str] = mapped_column(String(64))
    notification_id: Mapped[int] = mapped_column()


class WorkflowReminder(Base):
    __tablename__ = 'workflow_reminders'
    source_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)

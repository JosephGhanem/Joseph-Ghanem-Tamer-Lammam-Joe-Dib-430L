from datetime import datetime
from enum import Enum
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from shared.models import Base, now


class ActionStatus(str, Enum):
    PENDING = 'Pending'
    PROGRESS = 'In Progress'
    COMPLETED = 'Completed'


class Playbook(Base):
    __tablename__ = 'playbooks'
    __table_args__ = (CheckConstraint("severity IN ('Low','Medium','High','Critical')", name='playbook_severity'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    incident_category: Mapped[str] = mapped_column(String(100))
    severity: Mapped[str] = mapped_column(String(15))
    created_by: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='RESTRICT'))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class ResponseAction(Base):
    __tablename__ = 'response_actions'
    __table_args__ = (
        UniqueConstraint('playbook_id', 'step_number', name='uq_playbook_step'),
        CheckConstraint('step_number > 0', name='action_step'),
        CheckConstraint("status IN ('Pending','In Progress','Completed')", name='action_status'),
        CheckConstraint("(status = 'Completed') = (completed_at IS NOT NULL)", name='action_completion'),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    playbook_id: Mapped[int] = mapped_column(ForeignKey('playbooks.id', ondelete='CASCADE'), index=True)
    description: Mapped[str] = mapped_column(Text)
    step_number: Mapped[int] = mapped_column()
    status: Mapped[str] = mapped_column(String(15), default='Pending')
    assigned_user_id: Mapped[int | None] = mapped_column(ForeignKey('users.id', ondelete='RESTRICT'))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ActionHistory(Base):
    __tablename__ = 'action_history'
    __table_args__ = (Index('ix_action_history_playbook_id_id', 'playbook_id', 'id'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    # Snapshot IDs deliberately survive deletion of the playbook and its actions.
    action_id: Mapped[int] = mapped_column(index=True)
    playbook_id: Mapped[int] = mapped_column(index=True)
    actor_id: Mapped[int | None] = mapped_column(ForeignKey('users.id', ondelete='RESTRICT'))
    previous_status: Mapped[str | None] = mapped_column(String(15))
    status: Mapped[str] = mapped_column(String(15))
    assigned_user_id: Mapped[int | None] = mapped_column()
    description: Mapped[str] = mapped_column(Text)
    step_number: Mapped[int] = mapped_column()
    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)

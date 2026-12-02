"""Issue one reminder for each overdue critical alert."""
from datetime import timedelta
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from services.notifications.models import Notification, WorkflowReminder
from shared.models import AccountStatus, User, now


class WorkflowSettings(BaseSettings):
    joe_overdue_minutes: int = Field(default=60, ge=1, le=43200)


@lru_cache
def workflow_settings():
    return WorkflowSettings()


def issue_reminders(db, *, limit=100):
    minutes = workflow_settings().joe_overdue_minutes
    cutoff = now() - timedelta(minutes=minutes)
    pending = (select(Notification).join(User, Notification.user_id == User.id)
               .where(Notification.status == 'Unread',
                      Notification.severity == 'Critical',
                      Notification.notification_type != 'System Notification',
                      Notification.created_at <= cutoff,
                      User.account_status == AccountStatus.ACTIVE.value,
                      ~select(WorkflowReminder.source_id)
                      .where(WorkflowReminder.source_id == Notification.id).exists())
               .order_by(Notification.created_at, Notification.id)
               .limit(limit).with_for_update(of=Notification, skip_locked=True))
    alerts = db.scalars(pending).all()
    created = 0
    for alert in alerts:
        claim = (insert(WorkflowReminder).values(source_id=alert.id)
                 .on_conflict_do_nothing(index_elements=[WorkflowReminder.source_id])
                 .returning(WorkflowReminder.source_id))
        if db.scalar(claim) is None:
            continue
        created += 1
        db.add(Notification(user_id=alert.user_id, title='Critical alert awaiting acknowledgment',
                            notification_type='System Notification', severity='High',
                            message=f'Review the critical alert #{alert.id} in your notifications.'))
    db.commit()
    return {'created': created, 'threshold_minutes': minutes}

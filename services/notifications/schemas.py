from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from shared.models import Criticality
from shared.schemas import Input, PositiveID
from services.notifications.models import NotificationStatus, NotificationType


class NotificationCreate(Input):
    user_id: PositiveID
    title: str = Field(min_length=1, max_length=200)
    message: str = Field(min_length=1, max_length=10000)
    notification_type: NotificationType
    severity: Criticality


class NotificationView(NotificationCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: NotificationStatus
    created_at: datetime
    read_at: datetime | None


class DeletedReplay(BaseModel):
    status: Literal['already_processed'] = 'already_processed'
    notification_id: int
    deleted: Literal[True] = True

from datetime import datetime
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field
from services.playbooks.models import ActionStatus
from shared.models import Criticality
from shared.schemas import Input, Patch, PositiveID


class PlaybookCreate(Input):
    name: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=10000)
    incident_category: str = Field(min_length=1, max_length=100)
    severity: Criticality


class PlaybookView(PlaybookCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_by: int
    created_at: datetime


class ActionCreate(Input):
    description: str = Field(min_length=1, max_length=10000)
    step_number: PositiveID
    assigned_user_id: PositiveID | None = None


class ActionUpdate(Patch):
    status: ActionStatus | None = None
    assigned_user_id: PositiveID | None = None
    completed_at: AwareDatetime | None = None


class HistoryView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    action_id: int
    playbook_id: int
    actor_id: int | None
    previous_status: ActionStatus | None
    status: ActionStatus
    assigned_user_id: int | None
    description: str
    step_number: int
    changed_at: datetime


class ActionView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    playbook_id: int
    description: str
    step_number: int
    status: ActionStatus
    assigned_user_id: int | None
    completed_at: datetime | None


class ActionDetail(ActionView):
    history: list[HistoryView]


class PlaybookDetail(PlaybookView):
    actions: list[ActionDetail]
    total_actions: int
    completed_actions: int
    completion_percent: float

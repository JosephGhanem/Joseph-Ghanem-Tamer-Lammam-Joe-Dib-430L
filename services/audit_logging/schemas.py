from datetime import datetime, timezone
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator

from services.audit_logging.models import LogSeverity
from shared.schemas import Input, PositiveID


class LogCreate(Input):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=False)
    user_id: PositiveID | None
    action: str = Field(min_length=1, max_length=100, pattern=r'\S')
    # Joseph's automatic events may intentionally have an empty description.
    # Preserve that exact original value; public creation is stricter below.
    description: str = Field(max_length=10000)
    severity: LogSeverity
    related_service: str = Field(min_length=1, max_length=60, pattern=r'\S')
    timestamp: AwareDatetime | None = None

    @field_validator('timestamp')
    @classmethod
    def utc_timestamp(cls, value):
        return value.astimezone(timezone.utc) if value else None


class LogView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    user_id: int | None
    original_user_id: int | None = None
    action: str
    description: str
    timestamp: datetime
    severity: LogSeverity
    related_service: str


class DeletedReplay(BaseModel):
    status: Literal['already_processed'] = 'already_processed'
    log_id: int
    deleted: Literal[True] = True

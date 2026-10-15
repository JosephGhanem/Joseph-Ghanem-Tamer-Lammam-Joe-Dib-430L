import re
from datetime import datetime
from ipaddress import ip_address
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator
from shared.models import AccountStatus, AssetStatus, AssetType, Criticality, IncidentStatus, Role

Name = Annotated[str, Field(min_length=1, max_length=150)]
Department = Annotated[str, Field(min_length=1, max_length=100)]
PositiveID = Annotated[int, Field(gt=0)]


class Input(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)


class Patch(Input):
    @model_validator(mode='after')
    def nonempty(self):
        if not self.model_fields_set:
            raise ValueError('At least one update is required')
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError('Explicit null updates are not supported')
        return self


class Register(Input):
    full_name: Name
    username: str = Field(min_length=3, max_length=50, pattern=r'^[a-zA-Z0-9_.-]+$')
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    department: Department
    role: Role = Role.EMPLOYEE

    @field_validator('username', 'email', mode='after')
    @classmethod
    def normalized(cls, value):
        return str(value).lower()

    @field_validator('password')
    @classmethod
    def password_policy(cls, value):
        if not (re.search('[a-z]', value) and re.search('[A-Z]', value) and re.search('[0-9]', value) and re.search(r'[^\w\s]', value)):
            raise ValueError('Password needs uppercase, lowercase, a digit, and a symbol')
        return value


class Login(Input):
    identifier: str = Field(min_length=1, max_length=254, description='Username or email')
    password: str = Field(min_length=1, max_length=128)


class ProfileUpdate(Patch):
    full_name: Name | None = None
    email: EmailStr | None = None
    department: Department | None = None

    @field_validator('email')
    @classmethod
    def normalize(cls, value):
        return str(value).lower() if value is not None else None


class UserView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    username: str
    email: str
    department: str
    role: Role
    account_status: AccountStatus
    created_at: datetime
    last_login_at: datetime | None


class RoleUpdate(Input):
    role: Role


class StateUpdate(Input):
    account_status: AccountStatus


class AssetCreate(Input):
    name: Name
    asset_type: AssetType
    ip_address: str
    operating_system: str | None = Field(default=None, min_length=1, max_length=100)
    department: Department
    owner_id: PositiveID
    location: str | None = Field(default=None, min_length=1, max_length=200)
    criticality: Criticality
    status: AssetStatus = AssetStatus.ACTIVE

    @field_validator('ip_address')
    @classmethod
    def valid_ip(cls, value):
        return str(ip_address(value))


class AssetUpdate(Patch):
    name: Name | None = None
    owner_id: PositiveID | None = None
    department: Department | None = None
    criticality: Criticality | None = None
    status: AssetStatus | None = None
    location: str | None = Field(default=None, min_length=1, max_length=200)
    operating_system: str | None = Field(default=None, min_length=1, max_length=100)


class AssetView(AssetCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class IncidentCreate(Input):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=10000)
    category: str = Field(min_length=1, max_length=100)
    severity: Criticality
    reporter_id: PositiveID
    asset_id: PositiveID


class Assignment(Input):
    analyst_id: PositiveID


class StatusUpdate(Input):
    status: IncidentStatus


class NoteCreate(Input):
    content: str = Field(min_length=1, max_length=10000)


class NoteView(NoteCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    incident_id: int
    analyst_id: int
    created_at: datetime


class IncidentView(IncidentCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    assigned_analyst_id: int | None
    status: IncidentStatus
    created_at: datetime
    resolved_at: datetime | None


class IncidentDetail(IncidentView):
    notes: list[NoteView]


class TokenView(BaseModel):
    access_token: str
    token_type: str
    expires_in: int


class PermissionView(BaseModel):
    user_id: int
    role: Role
    permissions: list[str]


class HistoryView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    asset_id: int
    actor_id: int | None
    action: str
    snapshot: dict
    created_at: datetime

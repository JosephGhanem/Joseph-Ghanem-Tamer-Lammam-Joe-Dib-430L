from datetime import datetime
from decimal import Decimal
from typing import Annotated
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator
from shared.models import Criticality
from shared.schemas import Input, Patch, PositiveID
from services.vulnerabilities.models import VulnerabilityStatus

Score = Annotated[Decimal, Field(ge=0, le=10, max_digits=3, decimal_places=1)]


class VulnerabilityCreate(Input):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=10000)
    cve_identifier: str = Field(min_length=13, max_length=40, pattern=r'^CVE-[0-9]{4}-[0-9]{4,}$')
    cvss_score: Score
    severity: Criticality
    asset_id: PositiveID
    discovery_source: str = Field(min_length=1, max_length=255)

    @field_validator('cve_identifier', mode='before')
    @classmethod
    def normalize_cve(cls, value):
        return value.strip().upper() if isinstance(value, str) else value


class VulnerabilityUpdate(Patch):
    description: str | None = Field(None, min_length=1, max_length=10000)
    cvss_score: Score | None = None
    severity: Criticality | None = None
    status: VulnerabilityStatus | None = None
    resolved_at: AwareDatetime | None = None


class VulnerabilityView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    cve_identifier: str
    cvss_score: Decimal
    severity: Criticality
    asset_id: int
    discovery_source: str
    status: VulnerabilityStatus
    created_at: datetime
    resolved_at: datetime | None

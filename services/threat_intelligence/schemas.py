import re
from datetime import datetime
from ipaddress import ip_address

import idna
from pydantic import BaseModel, ConfigDict, Field, model_validator

from shared.models import Criticality
from shared.schemas import Input, Patch
from services.threat_intelligence.models import ThreatType


def canonical_value(kind: ThreatType, value: str) -> str:
    value = value.strip()
    if kind == ThreatType.IP:
        if '%' in value:
            raise ValueError('IP indicators cannot contain a scope identifier')
        return str(ip_address(value))
    if kind == ThreatType.DOMAIN:
        try:
            domain = idna.encode(value.removesuffix('.'), uts46=True, std3_rules=True).decode().lower()
        except idna.IDNAError:
            raise ValueError('Provide a bare domain name, without a URL, path, or port')
        if len(domain) > 253 or '.' not in domain:
            raise ValueError('A domain must contain valid dot-separated labels')
        try:
            ip_address(domain)
        except ValueError:
            return domain
        raise ValueError('Use the IP Address threat type for an IP address')
    if kind == ThreatType.HASH:
        if not re.fullmatch(r'(?:[0-9a-fA-F]{32}|[0-9a-fA-F]{40}|[0-9a-fA-F]{64})', value):
            raise ValueError('File hashes must be hexadecimal MD5, SHA-1, or SHA-256 values')
        return value.lower()
    return value


class ThreatCreate(Input):
    threat_type: ThreatType
    threat_value: str = Field(min_length=1, max_length=512)
    description: str = Field(min_length=1, max_length=10000)
    severity: Criticality
    source: str = Field(min_length=1, max_length=255)

    @model_validator(mode='after')
    def normalize_indicator(self):
        self.threat_value = canonical_value(self.threat_type, self.threat_value)
        return self


class ThreatUpdate(Patch):
    description: str | None = Field(default=None, min_length=1, max_length=10000)
    severity: Criticality | None = None
    source: str | None = Field(default=None, min_length=1, max_length=255)


class ThreatView(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    threat_type: ThreatType
    threat_value: str
    description: str
    severity: Criticality
    source: str
    date_added: datetime

"""Small validation example, not an implementation of POST /threats.

Exercise: explain this validator, then write domain and hash validation yourself
using the acceptance cases in docs/tamer-learning-milestone.md.
"""
from ipaddress import ip_address

from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field, field_validator

from shared.errors import install_errors

PREFIX = '/Tamer-Lammam'
app = FastAPI(
    title='Tamer Lammam — IP validation practice',
    description='Learning-only validation: no authentication, persistence, or required service APIs yet.',
    docs_url=PREFIX + '/docs', redoc_url=None, openapi_url=PREFIX + '/openapi.json',
)
install_errors(app)


class IPIndicator(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)
    value: str = Field(min_length=1, max_length=45, description='An IPv4 or IPv6 address')

    @field_validator('value')
    @classmethod
    def valid_ip(cls, value: str) -> str:
        # Parse the whole address and return its canonical text representation.
        return str(ip_address(value))


class FieldError(BaseModel):
    field: str
    message: str


class ValidationFailure(BaseModel):
    status: str
    message: str
    errors: list[FieldError]


@app.post(PREFIX + '/practice/ip-indicators/validate', response_model=IPIndicator,
          responses={422: {'model': ValidationFailure, 'description': 'Input validation failed'}},
          tags=['Learning exercise'], summary='Validate an IP indicator without storing it')
def validate_ip(indicator: IPIndicator):
    return indicator

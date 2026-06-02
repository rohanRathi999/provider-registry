import uuid
from datetime import datetime

from pydantic import BaseModel, field_validator


class ProviderCreate(BaseModel):
    name: str
    npi: str
    license_number: str
    state: str

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("name cannot be empty")
        return v.strip()


class ProviderCreateResponse(BaseModel):
    provider_id: uuid.UUID
    validation_status: str


class ProviderResponse(BaseModel):
    id: uuid.UUID
    name: str
    npi: str
    license_number: str
    state: str
    validation_status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ValidationErrorDetail(BaseModel):
    field: str
    message: str


class ValidationErrorResponse(BaseModel):
    validation_status: str = "invalid"
    errors: list[ValidationErrorDetail]

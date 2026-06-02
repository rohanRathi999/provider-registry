import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware import require_api_key
from app.models import Provider
from app.schemas import (
    ProviderCreate,
    ProviderCreateResponse,
    ProviderResponse,
    ValidationErrorDetail,
    ValidationErrorResponse,
)
from app.validation import validate_license_number, validate_npi, validate_state

router = APIRouter(prefix="/api/v1", dependencies=[Depends(require_api_key)])


@router.post(
    "/providers",
    status_code=status.HTTP_201_CREATED,
    response_model=ProviderCreateResponse,
    responses={422: {"model": ValidationErrorResponse}, 409: {"description": "NPI already registered"}},
)
async def create_provider(
    payload: ProviderCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ProviderCreateResponse:
    errors: list[ValidationErrorDetail] = []

    if not validate_npi(payload.npi):
        errors.append(ValidationErrorDetail(field="npi", message="NPI failed Luhn checksum or is not 10 digits"))
    if not validate_license_number(payload.license_number):
        errors.append(ValidationErrorDetail(field="license_number", message="must be 3–20 alphanumeric characters or hyphens"))
    if not validate_state(payload.state):
        errors.append(ValidationErrorDetail(field="state", message=f"invalid US state code: {payload.state}"))

    if errors:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=ValidationErrorResponse(errors=errors).model_dump(),
        )

    provider = Provider(
        name=payload.name,
        npi=payload.npi,
        license_number=payload.license_number,
        state=payload.state,
        validation_status="valid",
    )
    db.add(provider)
    try:
        await db.commit()
        await db.refresh(provider)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"error": "NPI already registered"},
        )

    return ProviderCreateResponse(provider_id=provider.id, validation_status=provider.validation_status)


@router.get(
    "/providers/{provider_id}",
    response_model=ProviderResponse,
)
async def get_provider(
    provider_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ProviderResponse:
    result = await db.execute(select(Provider).where(Provider.id == provider_id))
    provider = result.scalar_one_or_none()
    if provider is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={"error": "provider not found"})
    return ProviderResponse.model_validate(provider)

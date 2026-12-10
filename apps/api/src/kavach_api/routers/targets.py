"""Targets and ownership verification endpoints."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from kavach_api.db import get_db
from kavach_api.deps import CurrentUser, get_current_user
from kavach_api.models.orm import TargetORM
from kavach_api.schemas.api import TargetCreate, TargetResponse, VerifyRequest, VerifyResponse
from kavach_core.enums import VerificationMethod, VerificationStatus
from kavach_policy import OwnershipVerifier

router = APIRouter(prefix="/api/v1/targets", tags=["targets"])
_verifier = OwnershipVerifier()


@router.get("", response_model=list[TargetResponse])
async def list_targets(
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[TargetResponse]:
    res = await db.execute(select(TargetORM).where(TargetORM.tenant_id == user.tenant_id))
    rows = res.scalars().all()
    return [
        TargetResponse(
            id=r.id,
            type=r.type,
            value=r.value,
            verification_status=r.verification_status,
            verification_method=r.verification_method,
            created_at=r.created_at,
        )
        for r in rows
    ]


@router.post("", response_model=TargetResponse, status_code=201)
async def create_target(
    payload: TargetCreate,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TargetResponse:
    row = TargetORM(
        tenant_id=user.tenant_id,
        type=payload.type.value,
        value=payload.value,
        tags=payload.tags,
    )
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return TargetResponse(
        id=row.id,
        type=row.type,
        value=row.value,
        verification_status=row.verification_status,
        verification_method=row.verification_method,
        created_at=row.created_at,
    )


@router.post("/{target_id}/verify", response_model=VerifyResponse)
async def request_verification(
    target_id: str,
    payload: VerifyRequest,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> VerifyResponse:
    res = await db.execute(
        select(TargetORM).where(TargetORM.id == target_id, TargetORM.tenant_id == user.tenant_id)
    )
    row = res.scalar_one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Target not found")

    challenge = _verifier.create_challenge(
        target_id=UUID(row.id),
        target_value=row.value,
        method=payload.method,
    )
    row.verification_method = payload.method.value
    row.verification_token = challenge.token
    row.verification_status = VerificationStatus.PENDING.value
    if payload.method == VerificationMethod.PASSIVE_ONLY:
        row.verification_status = VerificationStatus.VERIFIED.value
        row.verified_at = datetime.now(UTC)
    await db.commit()
    return VerifyResponse(
        target_id=row.id,
        method=payload.method.value,
        token=challenge.token,
        expected_record=challenge.expected_record,
        status=row.verification_status,
    )


@router.get("/{target_id}/verification")
async def get_verification(
    target_id: str,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, str | None]:
    res = await db.execute(
        select(TargetORM).where(TargetORM.id == target_id, TargetORM.tenant_id == user.tenant_id)
    )
    row = res.scalar_one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Target not found")
    return {
        "target_id": row.id,
        "status": row.verification_status,
        "method": row.verification_method,
    }

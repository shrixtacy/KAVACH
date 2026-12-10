"""Pydantic request/response schemas for KAVACH API."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from kavach_core.enums import (
    FindingStatus,
    ScanKind,
    ScanMode,
    TargetType,
    VerificationMethod,
)


class TokenRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TargetCreate(BaseModel):
    type: TargetType
    value: str
    tags: dict[str, str] = Field(default_factory=dict)


class TargetResponse(BaseModel):
    id: str
    type: str
    value: str
    verification_status: str
    verification_method: str | None = None
    created_at: datetime


class VerifyRequest(BaseModel):
    method: VerificationMethod = VerificationMethod.DNS_TXT


class VerifyResponse(BaseModel):
    target_id: str
    method: str
    token: str
    expected_record: str
    status: str


class ScanCreate(BaseModel):
    target_id: str
    kind: ScanKind = ScanKind.CRYPTO
    mode: ScanMode = ScanMode.PASSIVE
    ports: list[int] = Field(default_factory=lambda: [443])


class ScanResponse(BaseModel):
    id: str
    target_id: str
    kind: str
    mode: str
    status: str
    started_at: datetime
    finished_at: datetime | None = None


class FindingPatch(BaseModel):
    status: FindingStatus
    note: str | None = None


class RemediationRequest(BaseModel):
    kind: str = "nginx"
    domain: str
    upstream: str = "http://127.0.0.1:8080"


class PolicyCreate(BaseModel):
    name: str
    rules: dict[str, Any] = Field(default_factory=dict)

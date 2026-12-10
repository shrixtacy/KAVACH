"""Core Pydantic v2 domain models for KAVACH."""

from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from kavach_core.enums import (
    AssetType,
    CryptoPrimitive,
    FindingStatus,
    FindingType,
    QuantumStatus,
    ScanKind,
    ScanMode,
    ScanStatus,
    Severity,
    TargetType,
    VerificationMethod,
    VerificationStatus,
)


def utc_now() -> datetime:
    return datetime.now(UTC)


class Location(BaseModel):
    """Where a finding or crypto asset was observed."""

    url: str | None = None
    host: str | None = None
    port: int | None = None
    file_path: str | None = None
    line_start: int | None = None
    line_end: int | None = None
    endpoint: str | None = None

    def to_uri(self) -> str:
        if self.url:
            return self.url
        if self.host and self.port:
            return f"tls://{self.host}:{self.port}"
        if self.host:
            return self.host
        if self.file_path:
            if self.line_start is not None:
                return f"{self.file_path}:{self.line_start}"
            return self.file_path
        return "unknown"


class Evidence(BaseModel):
    """Redacted proof or snippet supporting a finding."""

    kind: str = Field(description="http_exchange, tls_handshake, code_snippet, command_output")
    summary: str
    content: str = ""
    redacted: bool = True


class Remediation(BaseModel):
    """Actionable fix guidance for a finding."""

    summary: str
    steps: list[str] = Field(default_factory=list)
    replacement_algorithms: list[str] = Field(default_factory=list)
    config_snippet: str | None = None
    references: list[str] = Field(default_factory=list)


class Finding(BaseModel):
    """Unified finding schema across all scanners and agents."""

    id: UUID = Field(default_factory=uuid4)
    scan_id: UUID = Field(default_factory=uuid4)
    target_id: UUID = Field(default_factory=uuid4)
    type: FindingType
    title: str
    description: str
    severity: Severity
    cvss_v4: float | None = Field(default=None, ge=0.0, le=10.0)
    epss: float | None = Field(default=None, ge=0.0, le=1.0)
    cwe: list[str] = Field(default_factory=list)
    owasp: list[str] = Field(default_factory=list)
    location: Location
    evidence: list[Evidence] = Field(default_factory=list)
    source_tool: str
    status: FindingStatus = FindingStatus.OPEN
    validated: bool = False
    fingerprint: str = ""
    remediation: Remediation | None = None
    quantum_relevance: bool = False
    created_at: datetime = Field(default_factory=utc_now)

    def model_post_init(self, __context: Any) -> None:
        if not self.fingerprint:
            raw = f"{self.type}:{self.title}:{self.location.to_uri()}:{self.source_tool}"
            self.fingerprint = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:32]


class CryptoAsset(BaseModel):
    """Discovered cryptographic asset for CBOM and quantum risk scoring."""

    id: UUID = Field(default_factory=uuid4)
    target_id: UUID = Field(default_factory=uuid4)
    scan_id: UUID = Field(default_factory=uuid4)
    asset_type: AssetType = AssetType.ALGORITHM
    name: str
    algorithm: str
    primitive: CryptoPrimitive = CryptoPrimitive.OTHER
    parameter_set: str | None = None
    quantum_status: QuantumStatus = QuantumStatus.UNKNOWN
    nist_quantum_security_level: int = Field(default=0, ge=0, le=5)
    location: Location
    internet_facing: bool = True
    data_secrecy_years: float = Field(default=5.0, ge=0.0)
    metadata: dict[str, Any] = Field(default_factory=dict)
    first_seen: datetime = Field(default_factory=utc_now)
    last_seen: datetime = Field(default_factory=utc_now)


class AttackStep(BaseModel):
    """Single step in a validated multi-step attack chain."""

    order: int
    finding_id: UUID | None = None
    title: str
    technique: str
    target_uri: str
    evidence_summary: str


class AttackChain(BaseModel):
    """Multi-step attack path constructed by the Chainer agent."""

    id: UUID = Field(default_factory=uuid4)
    scan_id: UUID
    title: str
    steps: list[AttackStep] = Field(default_factory=list)
    impact: str
    score: float = Field(default=0.0, ge=0.0, le=10.0)


class ScanBudget(BaseModel):
    """Hard execution limits enforced outside any LLM."""

    max_steps: int = 25
    max_requests: int = 200
    max_tokens: int = 100_000
    max_duration_seconds: int = 300


class ScanConfig(BaseModel):
    """Configuration for a scan execution."""

    kind: ScanKind = ScanKind.CRYPTO
    mode: ScanMode = ScanMode.PASSIVE
    ports: list[int] = Field(default_factory=lambda: [443])
    budget: ScanBudget = Field(default_factory=ScanBudget)
    include_subdomains: bool = False


class Target(BaseModel):
    """Scan target with ownership verification metadata."""

    id: UUID = Field(default_factory=uuid4)
    tenant_id: UUID = Field(default_factory=uuid4)
    type: TargetType
    value: str
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    verification_method: VerificationMethod | None = None
    verified_at: datetime | None = None
    tags: dict[str, str] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=utc_now)


class VerificationChallenge(BaseModel):
    """Ownership verification challenge token."""

    id: UUID = Field(default_factory=uuid4)
    target_id: UUID
    method: VerificationMethod
    token: str
    expected_record: str
    status: VerificationStatus = VerificationStatus.PENDING
    expires_at: datetime


class ScanResult(BaseModel):
    """Aggregated output of a scan."""

    scan_id: UUID = Field(default_factory=uuid4)
    target_id: UUID = Field(default_factory=uuid4)
    target_value: str
    kind: ScanKind
    mode: ScanMode
    status: ScanStatus = ScanStatus.COMPLETED
    findings: list[Finding] = Field(default_factory=list)
    crypto_assets: list[CryptoAsset] = Field(default_factory=list)
    attack_chains: list[AttackChain] = Field(default_factory=list)
    started_at: datetime = Field(default_factory=utc_now)
    finished_at: datetime | None = None

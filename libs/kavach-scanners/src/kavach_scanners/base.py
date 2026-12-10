"""Scanner plugin ABC, ScanContext, and ScopeGuard-wrapped network client."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any
from uuid import UUID, uuid4

import httpx

from kavach_core.enums import FindingType, ScanMode, Severity
from kavach_core.models import CryptoAsset, Evidence, Location, Remediation
from kavach_policy import ScopeGuard


class ScopedNetworkClient:
    """All network I/O from scanners MUST go through this ScopeGuard-wrapped client."""

    def __init__(self, guard: ScopeGuard, *, scan_id: UUID | None = None) -> None:
        self._guard = guard
        self._scan_id = scan_id

    def check_host(self, host: str, *, technique: str = "tls_probe") -> list[str]:
        return self._guard.validate_target_host(
            host, technique=technique, actor="scanner", scan_id=self._scan_id
        )

    async def http_get(self, url: str, *, timeout: float = 10.0) -> httpx.Response:
        parsed = httpx.URL(url)
        host = parsed.host or ""
        self.check_host(host, technique="http_get")
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as client:
            return await client.get(url)


@dataclass
class ScanContext:
    """Execution context passed to every scanner plugin."""

    target_value: str
    target_id: UUID = field(default_factory=uuid4)
    scan_id: UUID = field(default_factory=uuid4)
    mode: ScanMode = ScanMode.PASSIVE
    ports: list[int] = field(default_factory=lambda: [443])
    net: ScopedNetworkClient | None = None
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class RawFinding:
    """Unnormalized finding or crypto asset produced by a scanner."""

    source_tool: str
    type: FindingType
    title: str
    description: str
    severity: Severity
    location: Location
    cwe: list[str] = field(default_factory=list)
    owasp: list[str] = field(default_factory=list)
    evidence: list[Evidence] = field(default_factory=list)
    remediation: Remediation | None = None
    quantum_relevance: bool = False
    crypto_asset: CryptoAsset | None = None
    cvss_v4: float | None = None
    epss: float | None = None


class Scanner(ABC):
    """Base interface that every KAVACH scanner plugin implements."""

    name: str
    version: str
    requires_verification: bool = False

    @abstractmethod
    async def run(self, ctx: ScanContext) -> AsyncIterator[RawFinding]:
        """Run the scan and yield RawFinding objects."""
        raise NotImplementedError
        yield  # pragma: no cover

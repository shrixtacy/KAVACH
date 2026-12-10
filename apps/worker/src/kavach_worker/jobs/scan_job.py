"""Arq job: scan domain or repository in isolated context."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from kavach_core.enums import ScanMode
from kavach_core.models import CryptoAsset, Finding
from kavach_scanners import ScanContext, ScannerRegistry, ScopedNetworkClient, normalize_raw_finding
from kavach_scoring import compute_quantum_readiness
from kavach_worker.scope_guard import build_worker_guard


async def run_scan_job(
    _ctx: dict[str, Any],
    *,
    scan_id: str,
    target_id: str,
    target_value: str,
    scanners: list[str] | None = None,
    mode: str = "passive",
) -> dict[str, Any]:
    """Execute requested scanners under ScopeGuard and return normalized results."""
    guard = build_worker_guard({target_value})
    net = ScopedNetworkClient(guard, scan_id=UUID(scan_id))
    scan_ctx = ScanContext(
        target_value=target_value,
        target_id=UUID(target_id),
        scan_id=UUID(scan_id),
        mode=ScanMode(mode),
        net=net,
    )
    reg = ScannerRegistry()
    findings: list[Finding] = []
    assets: list[CryptoAsset] = []

    for name in scanners or ["tls"]:
        scanner = reg.get(name)
        async for raw in scanner.run(scan_ctx):
            findings.append(normalize_raw_finding(raw, scan_ctx))
            if raw.crypto_asset is not None:
                assets.append(raw.crypto_asset)

    score = compute_quantum_readiness(assets)
    return {
        "scan_id": scan_id,
        "score": score.score,
        "grade": score.grade,
        "findings_count": len(findings),
        "assets_count": len(assets),
    }

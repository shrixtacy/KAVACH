"""Local scanner execution without requiring the control-plane server."""

from __future__ import annotations

import asyncio
from pathlib import Path
from uuid import uuid4

from kavach_cbom import build_cbom
from kavach_core.enums import ScanKind, ScanMode
from kavach_core.models import CryptoAsset, Finding, ScanResult
from kavach_policy import ScopeGuard, ScopePolicy
from kavach_scanners import ScanContext, ScannerRegistry, ScopedNetworkClient, normalize_raw_finding
from kavach_scoring import QuantumReadinessReport, compute_quantum_readiness


async def _run_local_async(
    target: str,
    *,
    kind: str = "auto",
    ports: list[int] | None = None,
    allow_private: bool = False,
) -> tuple[ScanResult, QuantumReadinessReport, dict]:
    is_path = Path(target).exists()
    if kind == "auto":
        selected_scanners = ["repo", "deps", "secrets"] if is_path else ["tls"]
        scan_kind = ScanKind.CRYPTO
    elif kind == "repo":
        selected_scanners = ["repo", "deps", "secrets"]
        scan_kind = ScanKind.CRYPTO
    elif kind == "full":
        selected_scanners = ["repo", "deps", "secrets"] if is_path else ["tls", "web", "ssh"]
        scan_kind = ScanKind.FULL
    else:
        selected_scanners = ["tls"]
        scan_kind = ScanKind.CRYPTO

    host = target.replace("https://", "").replace("http://", "").split("/")[0].split(":")[0]
    guard = ScopeGuard(
        ScopePolicy(allowed_hosts={host}, allow_private_ips=allow_private)
    )
    scan_id = uuid4()
    target_id = uuid4()
    ctx = ScanContext(
        target_value=target,
        target_id=target_id,
        scan_id=scan_id,
        mode=ScanMode.PASSIVE,
        ports=ports or [443],
        net=ScopedNetworkClient(guard, scan_id=scan_id),
    )

    reg = ScannerRegistry()
    findings: list[Finding] = []
    assets: list[CryptoAsset] = []

    for name in selected_scanners:
        scanner = reg.get(name)
        async for raw in scanner.run(ctx):
            findings.append(normalize_raw_finding(raw, ctx))
            if raw.crypto_asset is not None:
                assets.append(raw.crypto_asset)

    result = ScanResult(
        scan_id=scan_id,
        target_id=target_id,
        target_value=target,
        kind=scan_kind,
        mode=ScanMode.PASSIVE,
        findings=findings,
        crypto_assets=assets,
    )
    score = compute_quantum_readiness(assets)
    cbom = build_cbom(assets, target_name=target)
    return result, score, cbom


def run_local_scan(
    target: str,
    *,
    kind: str = "auto",
    ports: list[int] | None = None,
    allow_private: bool = False,
) -> tuple[ScanResult, QuantumReadinessReport, dict]:
    return asyncio.run(
        _run_local_async(target, kind=kind, ports=ports, allow_private=allow_private)
    )

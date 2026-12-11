"""Scans, findings, CBOM, scoring, remediation, reports, policies, and webhooks."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from kavach_api.db import get_db
from kavach_api.deps import CurrentUser, get_current_user
from kavach_api.models.orm import (
    CryptoAssetORM,
    FindingORM,
    PolicyORM,
    ScanORM,
    TargetORM,
)
from kavach_api.schemas.api import (
    FindingPatch,
    PolicyCreate,
    RemediationRequest,
    ScanCreate,
    ScanResponse,
)
from kavach_cbom import build_cbom
from kavach_core.enums import (
    AssetType,
    CryptoPrimitive,
    FindingType,
    QuantumStatus,
    ScanKind,
    ScanMode,
    ScanStatus,
    Severity,
    VerificationStatus,
)
from kavach_core.errors import VerificationRequiredError
from kavach_core.models import CryptoAsset, Finding, Location, ScanResult
from kavach_policy import ScopeGuard, ScopePolicy
from kavach_remediation import generate_pq_tls_config
from kavach_reporting import render_csv, render_html, render_markdown, render_sarif
from kavach_scanners import ScanContext, ScannerRegistry, ScopedNetworkClient, normalize_raw_finding
from kavach_scoring import compute_quantum_readiness

router = APIRouter(prefix="/api/v1", tags=["scans"])
_registry = ScannerRegistry()


@router.get("/scans", response_model=list[ScanResponse])
async def list_scans(
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[ScanResponse]:
    res = await db.execute(
        select(ScanORM)
        .where(ScanORM.tenant_id == user.tenant_id)
        .order_by(ScanORM.started_at.desc())
    )
    return [
        ScanResponse(
            id=s.id,
            target_id=s.target_id,
            kind=s.kind,
            mode=s.mode,
            status=s.status,
            started_at=s.started_at,
            finished_at=s.finished_at,
        )
        for s in res.scalars().all()
    ]


@router.post("/scans", response_model=ScanResponse, status_code=201)
async def create_scan(
    payload: ScanCreate,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ScanResponse:
    t_res = await db.execute(
        select(TargetORM).where(
            TargetORM.id == payload.target_id, TargetORM.tenant_id == user.tenant_id
        )
    )
    target = t_res.scalar_one_or_none()
    if not target:
        raise HTTPException(status_code=404, detail="Target not found")

    guard = ScopeGuard(ScopePolicy(allowed_hosts={target.value}))
    try:
        guard.check_scan_authorized(
            mode=payload.mode,
            verification_status=VerificationStatus(target.verification_status),
        )
    except VerificationRequiredError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc

    scan = ScanORM(
        tenant_id=user.tenant_id,
        target_id=target.id,
        kind=payload.kind.value,
        mode=payload.mode.value,
        status=ScanStatus.RUNNING.value,
        config={"ports": payload.ports},
    )
    db.add(scan)
    await db.commit()
    await db.refresh(scan)

    # Execute passive/local scanners inline for immediate OSS feedback; worker handles heavy jobs
    scanner_names = ["tls"] if target.type in ("domain", "url") else ["repo", "deps", "secrets"]
    ctx = ScanContext(
        target_value=target.value,
        target_id=UUID(target.id),
        scan_id=UUID(scan.id),
        mode=payload.mode,
        ports=payload.ports,
        net=ScopedNetworkClient(guard, scan_id=UUID(scan.id)),
    )
    for name in scanner_names:
        scanner = _registry.get(name)
        try:
            async for raw in scanner.run(ctx):
                finding = normalize_raw_finding(raw, ctx)
                db.add(
                    FindingORM(
                        id=str(finding.id),
                        tenant_id=user.tenant_id,
                        target_id=target.id,
                        scan_id=scan.id,
                        type=finding.type.value,
                        title=finding.title,
                        severity=finding.severity.value,
                        status=finding.status.value,
                        validated=finding.validated,
                        fingerprint=finding.fingerprint,
                        data=finding.model_dump(mode="json"),
                    )
                )
                if raw.crypto_asset is not None:
                    ca = raw.crypto_asset
                    db.add(
                        CryptoAssetORM(
                            id=str(ca.id),
                            tenant_id=user.tenant_id,
                            target_id=target.id,
                            scan_id=scan.id,
                            asset_type=ca.asset_type.value,
                            algorithm=ca.algorithm,
                            parameter_set=ca.parameter_set,
                            quantum_status=ca.quantum_status.value,
                            location=ca.location.to_uri(),
                            data=ca.model_dump(mode="json"),
                        )
                    )
        except Exception:
            continue

    scan.status = ScanStatus.COMPLETED.value
    scan.finished_at = datetime.now(UTC)
    await db.commit()
    await db.refresh(scan)

    return ScanResponse(
        id=scan.id,
        target_id=scan.target_id,
        kind=scan.kind,
        mode=scan.mode,
        status=scan.status,
        started_at=scan.started_at,
        finished_at=scan.finished_at,
    )


@router.get("/scans/{scan_id}", response_model=ScanResponse)
async def get_scan(
    scan_id: str,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ScanResponse:
    res = await db.execute(
        select(ScanORM).where(ScanORM.id == scan_id, ScanORM.tenant_id == user.tenant_id)
    )
    scan = res.scalar_one_or_none()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    return ScanResponse(
        id=scan.id,
        target_id=scan.target_id,
        kind=scan.kind,
        mode=scan.mode,
        status=scan.status,
        started_at=scan.started_at,
        finished_at=scan.finished_at,
    )


@router.post("/scans/{scan_id}/cancel")
async def cancel_scan(
    scan_id: str,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    res = await db.execute(
        select(ScanORM).where(ScanORM.id == scan_id, ScanORM.tenant_id == user.tenant_id)
    )
    scan = res.scalar_one_or_none()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    scan.status = ScanStatus.CANCELLED.value
    await db.commit()
    return {"id": scan.id, "status": scan.status}


@router.get("/findings")
async def list_findings(
    severity: str | None = Query(default=None),
    status: str | None = Query(default=None),
    validated: bool | None = Query(default=None),
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[dict[str, Any]]:
    stmt = select(FindingORM).where(FindingORM.tenant_id == user.tenant_id)
    if severity:
        stmt = stmt.where(FindingORM.severity == severity)
    if status:
        stmt = stmt.where(FindingORM.status == status)
    if validated is not None:
        stmt = stmt.where(FindingORM.validated == validated)
    res = await db.execute(stmt)
    return [
        {
            "id": r.id,
            "target_id": r.target_id,
            "scan_id": r.scan_id,
            "type": r.type,
            "title": r.title,
            "severity": r.severity,
            "status": r.status,
            "validated": r.validated,
            "fingerprint": r.fingerprint,
            "data": r.data,
        }
        for r in res.scalars().all()
    ]


@router.patch("/findings/{finding_id}")
async def update_finding(
    finding_id: str,
    payload: FindingPatch,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, str]:
    res = await db.execute(
        select(FindingORM).where(
            FindingORM.id == finding_id, FindingORM.tenant_id == user.tenant_id
        )
    )
    row = res.scalar_one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="Finding not found")
    row.status = payload.status.value
    await db.commit()
    return {"id": row.id, "status": row.status}


def _orm_to_crypto_asset(row: CryptoAssetORM) -> CryptoAsset:
    return CryptoAsset(
        id=UUID(row.id),
        target_id=UUID(row.target_id),
        scan_id=UUID(row.scan_id),
        asset_type=AssetType(row.asset_type),
        name=row.algorithm.upper(),
        algorithm=row.algorithm,
        primitive=CryptoPrimitive.OTHER,
        parameter_set=row.parameter_set,
        quantum_status=QuantumStatus(row.quantum_status),
        location=Location(host=row.location),
    )


@router.get("/cbom/{target_id}")
async def get_cbom(
    target_id: str,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    res = await db.execute(
        select(CryptoAssetORM).where(
            CryptoAssetORM.target_id == target_id, CryptoAssetORM.tenant_id == user.tenant_id
        )
    )
    assets = [_orm_to_crypto_asset(r) for r in res.scalars().all()]
    return build_cbom(assets, target_name=target_id)


@router.get("/score/{target_id}")
async def get_score(
    target_id: str,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    res = await db.execute(
        select(CryptoAssetORM).where(
            CryptoAssetORM.target_id == target_id, CryptoAssetORM.tenant_id == user.tenant_id
        )
    )
    assets = [_orm_to_crypto_asset(r) for r in res.scalars().all()]
    report = compute_quantum_readiness(assets)
    return {
        "target_id": target_id,
        "score": report.score,
        "quantum_risk": report.quantum_risk,
        "grade": report.grade,
        "total_assets": report.total_assets,
        "vulnerable_assets": report.vulnerable_assets,
        "safe_assets": report.safe_assets,
        "contributors": [vars(c) for c in report.contributors],
    }


@router.post("/remediations")
async def create_remediation(payload: RemediationRequest) -> dict[str, str]:
    config = generate_pq_tls_config(
        payload.kind,  # type: ignore[arg-type]
        domain=payload.domain,
        upstream=payload.upstream,
    )
    return {"kind": payload.kind, "domain": payload.domain, "config": config}


@router.get("/reports/{scan_id}")
async def get_report(
    scan_id: str,
    format: str = Query(default="markdown"),
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Response:
    s_res = await db.execute(
        select(ScanORM).where(ScanORM.id == scan_id, ScanORM.tenant_id == user.tenant_id)
    )
    scan = s_res.scalar_one_or_none()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    f_res = await db.execute(select(FindingORM).where(FindingORM.scan_id == scan_id))
    findings = [
        Finding(
            id=UUID(r.id),
            scan_id=UUID(r.scan_id),
            target_id=UUID(r.target_id),
            type=FindingType(r.type),
            title=r.title,
            description=str(r.data.get("description", r.title)),
            severity=Severity(r.severity),
            location=Location(host=str(r.data.get("location", {}).get("host", "target"))),
            source_tool=str(r.data.get("source_tool", "kavach")),
            validated=r.validated,
            fingerprint=r.fingerprint,
        )
        for r in f_res.scalars().all()
    ]
    result = ScanResult(
        scan_id=UUID(scan.id),
        target_id=UUID(scan.target_id),
        target_value=scan.target_id,
        kind=ScanKind(scan.kind),
        mode=ScanMode(scan.mode),
        findings=findings,
    )
    score = compute_quantum_readiness([])
    if format == "html":
        return Response(content=render_html(result, score), media_type="text/html")
    if format == "sarif":
        return Response(content=render_sarif(result), media_type="application/json")
    if format == "csv":
        return Response(content=render_csv(result), media_type="text/csv")
    return Response(content=render_markdown(result, score), media_type="text/markdown")


@router.post("/policies")
async def create_policy(
    payload: PolicyCreate,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    row = PolicyORM(tenant_id=user.tenant_id, name=payload.name, rules=payload.rules)
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return {"id": row.id, "name": row.name, "rules": row.rules}


@router.post("/integrations/github/webhook")
async def github_webhook(payload: dict[str, Any]) -> dict[str, str]:
    event_repo = payload.get("repository", {}).get("full_name", "unknown")
    return {"status": "accepted", "repository": str(event_repo)}

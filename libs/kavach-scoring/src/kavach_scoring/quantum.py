"""Deterministic Quantum Readiness Score (0-100) with explainability."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from kavach_core.enums import CryptoPrimitive, QuantumStatus
from kavach_core.models import CryptoAsset

_KEX_OR_ENC_PRIMITIVES = {
    CryptoPrimitive.KEM,
    CryptoPrimitive.KEY_AGREEMENT,
    CryptoPrimitive.PKE,
    CryptoPrimitive.AE,
    CryptoPrimitive.BLOCK_CIPHER,
    CryptoPrimitive.STREAM_CIPHER,
}

_SIG_PRIMITIVES = {CryptoPrimitive.SIGNATURE}


@dataclass(frozen=True)
class ScoreContributor:
    asset_name: str
    algorithm: str
    quantum_status: str
    location: str
    weight: float
    reason: str


@dataclass(frozen=True)
class QuantumReadinessReport:
    score: float
    quantum_risk: float
    total_assets: int
    vulnerable_assets: int
    weakened_assets: int
    safe_assets: int
    grade: str
    contributors: list[ScoreContributor] = field(default_factory=list)


def _vuln_factor(status: QuantumStatus) -> float:
    if status in (QuantumStatus.VULNERABLE, QuantumStatus.BROKEN_CLASSICALLY):
        return 1.0
    if status == QuantumStatus.WEAKENED:
        return 0.3
    return 0.0


def _score_to_grade(score: float) -> str:
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 55:
        return "C"
    if score >= 35:
        return "D"
    return "F"


def compute_quantum_readiness(
    assets: list[CryptoAsset],
    *,
    k: float = 0.15,
    top_n: int = 10,
) -> QuantumReadinessReport:
    """Compute Quantum Readiness Score (0-100) per KAVACH blueprint §6.3."""
    if not assets:
        return QuantumReadinessReport(
            score=100.0,
            quantum_risk=0.0,
            total_assets=0,
            vulnerable_assets=0,
            weakened_assets=0,
            safe_assets=0,
            grade="A",
            contributors=[],
        )

    total_weight = 0.0
    contributors: list[ScoreContributor] = []
    vuln_count = 0
    weak_count = 0
    safe_count = 0

    for asset in assets:
        vuln_i = _vuln_factor(asset.quantum_status)
        if asset.quantum_status in (QuantumStatus.VULNERABLE, QuantumStatus.BROKEN_CLASSICALLY):
            vuln_count += 1
        elif asset.quantum_status == QuantumStatus.WEAKENED:
            weak_count += 1
        elif asset.quantum_status in (QuantumStatus.SAFE, QuantumStatus.SAFE_HYBRID):
            safe_count += 1

        exposure_i = 1.0 if asset.internet_facing else 0.5
        hndl_i = min(1.0, asset.data_secrecy_years / 10.0) if asset.primitive in _KEX_OR_ENC_PRIMITIVES else 0.0
        sig_i = 0.6 if asset.primitive in _SIG_PRIMITIVES else 0.0
        # Fallback if primitive is OTHER/HASH so vulnerable hashes still contribute
        relevance = max(hndl_i, sig_i, 0.4 if vuln_i > 0 else 0.0)
        weight_i = vuln_i * exposure_i * relevance
        total_weight += weight_i

        if weight_i > 0:
            reason = (
                f"{asset.quantum_status.value} ({asset.primitive.value}), "
                f"exposure={exposure_i:.1f}, secrecy={asset.data_secrecy_years:.1f}y"
            )
            contributors.append(
                ScoreContributor(
                    asset_name=asset.name,
                    algorithm=asset.algorithm,
                    quantum_status=asset.quantum_status.value,
                    location=asset.location.to_uri(),
                    weight=round(weight_i, 4),
                    reason=reason,
                )
            )

    quantum_risk = 100.0 * (1.0 - math.exp(-k * total_weight))
    readiness_score = max(0.0, min(100.0, round(100.0 - quantum_risk, 2)))
    contributors.sort(key=lambda c: c.weight, reverse=True)

    return QuantumReadinessReport(
        score=readiness_score,
        quantum_risk=round(quantum_risk, 2),
        total_assets=len(assets),
        vulnerable_assets=vuln_count,
        weakened_assets=weak_count,
        safe_assets=safe_count,
        grade=_score_to_grade(readiness_score),
        contributors=contributors[:top_n],
    )

"""Adaptive Threat Protection: Risk Engine + Per-Tenant Anomaly + KAVACH Scan Integration + HIBP."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Literal

import httpx

RiskDecision = Literal["ALLOW", "STEP_UP_MFA", "BLOCK"]


@dataclass(frozen=True)
class AuthRiskContext:
    user_id: str
    tenant_id: str
    device_known: bool = True
    impossible_travel: bool = False
    velocity_per_min: int = 1
    bot_score: float = 0.0
    breached_password: bool = False
    open_high_critical_vulns: int = 0


@dataclass(frozen=True)
class RiskAssessment:
    score: int
    decision: RiskDecision
    scan_tightened: bool
    reasons: list[str] = field(default_factory=list)


async def check_hibp_k_anonymity(password: str) -> tuple[bool, int]:
    """Check if password appears in HIBP breaches using k-anonymity (5-char SHA-1 prefix only)."""
    sha1 = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()  # noqa: S324
    prefix, suffix = sha1[:5], sha1[5:]
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            resp = await client.get(f"https://api.pwnedpasswords.com/range/{prefix}")
            if resp.status_code != 200:
                return False, 0
            for line in resp.text.splitlines():
                h, _, count = line.partition(":")
                if h.strip() == suffix:
                    return True, int(count.strip())
    except Exception:
        return False, 0
    return False, 0


class AdaptiveRiskEngine:
    """Combines behavioral/device signals, per-tenant baselines, and KAVACH Scan findings."""

    def __init__(self) -> None:
        # Per-tenant observed mean velocity for adaptive anomaly detection
        self._tenant_velocity_baseline: dict[str, float] = {}

    def record_login_velocity(self, tenant_id: str, velocity: int) -> None:
        prev = self._tenant_velocity_baseline.get(tenant_id, 2.0)
        self._tenant_velocity_baseline[tenant_id] = round(0.8 * prev + 0.2 * velocity, 2)

    def evaluate(self, ctx: AuthRiskContext) -> RiskAssessment:
        score = 0
        reasons: list[str] = []
        scan_tightened = ctx.open_high_critical_vulns > 0

        if not ctx.device_known:
            score += 25
            reasons.append("Unrecognized device")
        if ctx.impossible_travel:
            score += 45
            reasons.append("Impossible travel detected")
        if ctx.breached_password:
            score += 40
            reasons.append("Password found in breach corpus (HIBP k-anonymity)")
        if ctx.bot_score >= 0.7:
            score += 35
            reasons.append(f"Automated bot/stuffing signal ({ctx.bot_score:.2f})")

        baseline = self._tenant_velocity_baseline.get(ctx.tenant_id, 3.0)
        if ctx.velocity_per_min > max(5.0, baseline * 3.0):
            score += 30
            reasons.append(f"Velocity anomaly ({ctx.velocity_per_min}/min vs tenant baseline {baseline:.1f})")

        if scan_tightened:
            boost = min(30, ctx.open_high_critical_vulns * 15)
            score += boost
            reasons.append(
                f"Policy tightened due to {ctx.open_high_critical_vulns} open high/critical KAVACH Scan finding(s)"
            )

        score = min(100, score)
        # Tighter thresholds when KAVACH Scan reports open vulnerabilities
        block_threshold = 65 if scan_tightened else 80
        mfa_threshold = 25 if scan_tightened else 40

        if score >= block_threshold:
            decision: RiskDecision = "BLOCK"
        elif score >= mfa_threshold:
            decision = "STEP_UP_MFA"
        else:
            decision = "ALLOW"

        self.record_login_velocity(ctx.tenant_id, ctx.velocity_per_min)
        return RiskAssessment(
            score=score,
            decision=decision,
            scan_tightened=scan_tightened,
            reasons=reasons,
        )

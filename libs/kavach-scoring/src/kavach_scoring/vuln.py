"""Vulnerability risk scoring formula per §6.3."""

from __future__ import annotations

from kavach_core.enums import Severity
from kavach_core.models import Finding

_SEVERITY_DEFAULT_CVSS = {
    Severity.CRITICAL: 9.5,
    Severity.HIGH: 7.5,
    Severity.MEDIUM: 5.0,
    Severity.LOW: 2.5,
    Severity.INFO: 0.0,
}


def compute_vulnerability_risk(
    finding: Finding,
    *,
    exposure: float = 1.0,
    asset_criticality: float = 1.0,
) -> float:
    """Compute risk = CVSS v4 base * EPSS * exposure * (1.5 if validated else 1.0) * criticality."""
    cvss = finding.cvss_v4 if finding.cvss_v4 is not None else _SEVERITY_DEFAULT_CVSS[finding.severity]
    epss = finding.epss if finding.epss is not None else 0.5
    validated_mult = 1.5 if finding.validated else 1.0
    return round(cvss * epss * exposure * validated_mult * asset_criticality, 4)

"""Normalizer: RawFinding -> Finding + fingerprint deduplication."""

from __future__ import annotations

from kavach_core.models import Finding
from kavach_scanners.base import RawFinding
from kavach_scanners.base import ScanContext


def normalize_raw_finding(raw: RawFinding, ctx: ScanContext) -> Finding:
    """Convert a tool-specific RawFinding into the unified Finding schema."""
    return Finding(
        scan_id=ctx.scan_id,
        target_id=ctx.target_id,
        type=raw.type,
        title=raw.title,
        description=raw.description,
        severity=raw.severity,
        cvss_v4=raw.cvss_v4,
        epss=raw.epss,
        cwe=raw.cwe,
        owasp=raw.owasp,
        location=raw.location,
        evidence=raw.evidence,
        source_tool=raw.source_tool,
        remediation=raw.remediation,
        quantum_relevance=raw.quantum_relevance,
    )


def deduplicate_findings(findings: list[Finding]) -> list[Finding]:
    """Deduplicate findings by their deterministic fingerprint."""
    seen: dict[str, Finding] = {}
    for finding in findings:
        if finding.fingerprint not in seen:
            seen[finding.fingerprint] = finding
    return list(seen.values())

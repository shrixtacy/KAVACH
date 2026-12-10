"""False-positive triage agent (Phase 1 low-risk LLM/heuristic feature)."""

from __future__ import annotations

from kavach_core.enums import FindingStatus, Severity
from kavach_core.models import Finding


def triage_findings(findings: list[Finding]) -> list[Finding]:
    """Classify obvious informational noise vs actionable findings."""
    triaged: list[Finding] = []
    for f in findings:
        if f.severity == Severity.INFO and not f.quantum_relevance and not f.evidence:
            f.status = FindingStatus.FALSE_POSITIVE
        triaged.append(f)
    return triaged

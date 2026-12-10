"""GitHub / GitLab PR bot draft builder."""

from __future__ import annotations

from dataclasses import dataclass

from kavach_core.models import Finding


@dataclass(frozen=True)
class PullRequestDraft:
    title: str
    branch: str
    body: str
    file_changes: dict[str, str]


def build_pr_draft(
    *,
    findings: list[Finding],
    file_changes: dict[str, str],
    branch: str = "kavach/pqc-remediation",
) -> PullRequestDraft:
    bullet_list = "\n".join(
        f"- **{f.title}** (`{f.severity.value}`) at `{f.location.to_uri()}`"
        for f in findings[:20]
    )
    body = (
        "## KAVACH Automated Quantum-Readiness & Security Remediation\n\n"
        "### Addressed Findings\n"
        f"{bullet_list}\n\n"
        "### Verification\n"
        "- Run unit tests and verify TLS handshake with `kavach scan`.\n"
    )
    return PullRequestDraft(
        title="chore(security): KAVACH PQC & crypto-agility remediation",
        branch=branch,
        body=body,
        file_changes=file_changes,
    )

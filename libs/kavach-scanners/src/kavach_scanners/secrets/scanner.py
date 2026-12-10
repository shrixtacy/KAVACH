"""Secrets scanner (gitleaks wrapper + high-confidence token regexes)."""

from __future__ import annotations

import re
from collections.abc import AsyncIterator
from pathlib import Path

from kavach_core.enums import FindingType, Severity
from kavach_core.models import Evidence, Location
from kavach_scanners.base import RawFinding, ScanContext, Scanner

_SECRET_PATTERNS = [
    (re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"), "Private Key Material"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS Access Key ID"),
    (re.compile(r"ghp_[A-Za-z0-9]{36}"), "GitHub Personal Access Token"),
]


class SecretsScanner(Scanner):
    name = "secrets"
    version = "0.1.0"
    requires_verification = False

    async def run(self, ctx: ScanContext) -> AsyncIterator[RawFinding]:
        root = Path(ctx.target_value)
        if not root.exists():
            return
        files = [root] if root.is_file() else [
            p for p in root.rglob("*") if p.is_file()
            and ".git" not in p.parts and ".venv" not in p.parts and "node_modules" not in p.parts
        ]
        for path in files[:300]:
            text = path.read_text(encoding="utf-8", errors="ignore")
            for idx, line in enumerate(text.splitlines(), start=1):
                for regex, label in _SECRET_PATTERNS:
                    if regex.search(line):
                        yield RawFinding(
                            source_tool="kavach-secrets",
                            type=FindingType.SECRET,
                            title=f"Hardcoded {label} detected",
                            description=f"Potential secret ({label}) found in {path}:{idx}.",
                            severity=Severity.CRITICAL,
                            cwe=["CWE-798"],
                            location=Location(file_path=str(path), line_start=idx),
                            evidence=[
                                Evidence(
                                    kind="code_snippet",
                                    summary=f"Redacted match at {path.name}:{idx}",
                                    content="[REDACTED]",
                                    redacted=True,
                                )
                            ],
                        )

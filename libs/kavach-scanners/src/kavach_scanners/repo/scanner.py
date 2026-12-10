"""Repository crypto & SAST scanner (Semgrep + built-in pattern fallback)."""

from __future__ import annotations

import re
from collections.abc import AsyncIterator
from pathlib import Path

from kavach_core.enums import (
    AssetType,
    CryptoPrimitive,
    FindingType,
    QuantumStatus,
    Severity,
)
from kavach_core.models import CryptoAsset, Evidence, Location, Remediation
from kavach_scanners.base import RawFinding, ScanContext, Scanner

_PATTERNS: list[tuple[re.Pattern[str], str, str, CryptoPrimitive, QuantumStatus, Severity, str]] = [
    (
        re.compile(r"rsa\.generate_private_key|RSA\.generate\(|crypto\.generateKeyPairSync\(['\"]rsa"),
        "RSA Key Generation",
        "rsa",
        CryptoPrimitive.PKE,
        QuantumStatus.VULNERABLE,
        Severity.HIGH,
        "ML-KEM / ML-DSA",
    ),
    (
        re.compile(r"ec\.generate_private_key|ECDSA|algorithm=['\"](RS256|ES256)['\"]"),
        "ECDSA / Asymmetric JWT Signing",
        "ecdsa",
        CryptoPrimitive.SIGNATURE,
        QuantumStatus.VULNERABLE,
        Severity.MEDIUM,
        "ML-DSA (FIPS 204)",
    ),
    (
        re.compile(r"hashlib\.md5\(|hashlib\.sha1\(|crypto\.createHash\(['\"](md5|sha1)['\"]\)"),
        "Broken Classical Hash (MD5/SHA-1)",
        "sha-1",
        CryptoPrimitive.HASH,
        QuantumStatus.BROKEN_CLASSICALLY,
        Severity.HIGH,
        "SHA-256 / SHA3-256",
    ),
]

_SCAN_EXTS = {".py", ".js", ".ts", ".tsx", ".go", ".java", ".rs"}


class RepoScanner(Scanner):
    name = "repo"
    version = "0.1.0"
    requires_verification = False

    async def run(self, ctx: ScanContext) -> AsyncIterator[RawFinding]:
        root = Path(ctx.target_value)
        if not root.exists():
            return

        files = [root] if root.is_file() else [
            p for p in root.rglob("*") if p.is_file() and p.suffix in _SCAN_EXTS
            and "node_modules" not in p.parts and ".venv" not in p.parts and ".git" not in p.parts
        ]

        for path in files[:500]:
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for idx, line in enumerate(text.splitlines(), start=1):
                for regex, title, alg, prim, q_status, sev, repl in _PATTERNS:
                    if regex.search(line):
                        loc = Location(file_path=str(path), line_start=idx, line_end=idx)
                        yield RawFinding(
                            source_tool="kavach-repo",
                            type=FindingType.CRYPTO,
                            title=title,
                            description=f"Detected {alg.upper()} usage at {path}:{idx}.",
                            severity=sev,
                            cwe=["CWE-327"],
                            location=loc,
                            quantum_relevance=True,
                            evidence=[
                                Evidence(
                                    kind="code_snippet",
                                    summary=f"{path.name}:{idx}",
                                    content=line.strip()[:200],
                                )
                            ],
                            remediation=Remediation(
                                summary=f"Migrate {alg.upper()} to {repl} via kavach-crypto.",
                                replacement_algorithms=[repl],
                            ),
                            crypto_asset=CryptoAsset(
                                target_id=ctx.target_id,
                                scan_id=ctx.scan_id,
                                asset_type=AssetType.ALGORITHM,
                                name=title,
                                algorithm=alg,
                                primitive=prim,
                                quantum_status=q_status,
                                location=loc,
                                internet_facing=False,
                            ),
                        )

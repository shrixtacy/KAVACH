"""Dependency SBOM/crypto-library scanner (Syft/Trivy + manifest inspection)."""

from __future__ import annotations

from collections.abc import AsyncIterator
from pathlib import Path

from kavach_core.enums import (
    AssetType,
    CryptoPrimitive,
    FindingType,
    QuantumStatus,
    Severity,
)
from kavach_core.models import CryptoAsset, Location
from kavach_scanners.base import RawFinding, ScanContext, Scanner

_CRYPTO_PACKAGES = {
    "cryptography": ("cryptography (Python)", "rsa/ecdsa/aes", QuantumStatus.VULNERABLE),
    "pycryptodome": ("pycryptodome", "rsa/aes", QuantumStatus.VULNERABLE),
    "jsonwebtoken": ("jsonwebtoken (JS)", "rs256/es256", QuantumStatus.VULNERABLE),
    "liboqs": ("liboqs", "ml-kem/ml-dsa", QuantumStatus.SAFE),
    "aws-lc-rs": ("aws-lc-rs", "x25519mlkem768", QuantumStatus.SAFE_HYBRID),
}


class DepsScanner(Scanner):
    name = "deps"
    version = "0.1.0"
    requires_verification = False

    async def run(self, ctx: ScanContext) -> AsyncIterator[RawFinding]:
        root = Path(ctx.target_value)
        if not root.exists():
            return
        manifests = list(root.rglob("pyproject.toml")) + list(root.rglob("package.json"))
        for manifest in manifests[:50]:
            text = manifest.read_text(encoding="utf-8", errors="ignore").lower()
            for pkg, (label, alg, q_status) in _CRYPTO_PACKAGES.items():
                if pkg in text:
                    loc = Location(file_path=str(manifest))
                    yield RawFinding(
                        source_tool="kavach-deps",
                        type=FindingType.DEPENDENCY,
                        title=f"Cryptographic dependency detected: {label}",
                        description=f"Package '{pkg}' found in {manifest}.",
                        severity=Severity.INFO if q_status == QuantumStatus.SAFE else Severity.LOW,
                        location=loc,
                        quantum_relevance=True,
                        crypto_asset=CryptoAsset(
                            target_id=ctx.target_id,
                            scan_id=ctx.scan_id,
                            asset_type=AssetType.ALGORITHM,
                            name=label,
                            algorithm=alg,
                            primitive=CryptoPrimitive.OTHER,
                            quantum_status=q_status,
                            location=loc,
                            internet_facing=False,
                        ),
                    )

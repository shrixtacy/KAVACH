"""Unit tests for kavach-core models and enums."""

from uuid import uuid4

from kavach_core import (
    AssetType,
    CryptoAsset,
    CryptoPrimitive,
    Finding,
    FindingType,
    Location,
    QuantumStatus,
    Severity,
)


def test_finding_fingerprint_is_deterministic() -> None:
    loc = Location(host="example.com", port=443)
    f1 = Finding(
        scan_id=uuid4(),
        target_id=uuid4(),
        type=FindingType.CRYPTO,
        title="RSA-2048 Key Exchange",
        description="Quantum-vulnerable RSA",
        severity=Severity.HIGH,
        location=loc,
        source_tool="tls-scanner",
        quantum_relevance=True,
    )
    f2 = Finding(
        scan_id=uuid4(),
        target_id=uuid4(),
        type=FindingType.CRYPTO,
        title="RSA-2048 Key Exchange",
        description="Different description",
        severity=Severity.HIGH,
        location=loc,
        source_tool="tls-scanner",
        quantum_relevance=True,
    )
    assert f1.fingerprint == f2.fingerprint
    assert len(f1.fingerprint) == 32


def test_crypto_asset_defaults() -> None:
    asset = CryptoAsset(
        asset_type=AssetType.ALGORITHM,
        name="X25519MLKEM768",
        algorithm="x25519mlkem768",
        primitive=CryptoPrimitive.KEM,
        quantum_status=QuantumStatus.SAFE_HYBRID,
        location=Location(host="pq.example.com", port=443),
    )
    assert asset.location.to_uri() == "tls://pq.example.com:443"
    assert asset.internet_facing is True

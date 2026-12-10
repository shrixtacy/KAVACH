"""Tests for CycloneDX 1.6 CBOM builder and validator."""

from kavach_cbom import build_cbom, validate_cbom
from kavach_core import AssetType, CryptoAsset, CryptoPrimitive, Location, QuantumStatus


def test_build_and_validate_cbom() -> None:
    assets = [
        CryptoAsset(
            asset_type=AssetType.ALGORITHM,
            name="RSA-2048",
            algorithm="rsa-2048",
            primitive=CryptoPrimitive.PKE,
            parameter_set="2048",
            quantum_status=QuantumStatus.VULNERABLE,
            nist_quantum_security_level=0,
            location=Location(host="api.example.com", port=443),
        ),
        CryptoAsset(
            asset_type=AssetType.ALGORITHM,
            name="X25519MLKEM768",
            algorithm="x25519mlkem768",
            primitive=CryptoPrimitive.KEM,
            parameter_set="768",
            quantum_status=QuantumStatus.SAFE_HYBRID,
            nist_quantum_security_level=3,
            location=Location(host="pq.example.com", port=443),
        ),
    ]
    cbom = build_cbom(assets, target_name="example.com")
    assert cbom["bomFormat"] == "CycloneDX"
    assert cbom["specVersion"] == "1.6"
    assert len(cbom["components"]) == 2
    assert validate_cbom(cbom) == []

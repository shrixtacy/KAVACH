"""Unit and Hypothesis property tests for kavach-scoring."""

from hypothesis import given
from hypothesis import strategies as st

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
from kavach_scoring import build_risk_graph, compute_quantum_readiness, compute_vulnerability_risk


def test_empty_assets_gives_100_score() -> None:
    report = compute_quantum_readiness([])
    assert report.score == 100.0
    assert report.grade == "A"


def test_vulnerable_vs_safe_assets() -> None:
    vuln = CryptoAsset(
        asset_type=AssetType.ALGORITHM,
        name="RSA-2048",
        algorithm="rsa-2048",
        primitive=CryptoPrimitive.PKE,
        quantum_status=QuantumStatus.VULNERABLE,
        location=Location(host="legacy.example.com", port=443),
    )
    safe = CryptoAsset(
        asset_type=AssetType.ALGORITHM,
        name="X25519MLKEM768",
        algorithm="x25519mlkem768",
        primitive=CryptoPrimitive.KEM,
        quantum_status=QuantumStatus.SAFE_HYBRID,
        location=Location(host="pq.example.com", port=443),
    )
    r_vuln = compute_quantum_readiness([vuln])
    r_safe = compute_quantum_readiness([safe])
    assert r_safe.score == 100.0
    assert r_vuln.score < r_safe.score
    assert len(r_vuln.contributors) == 1


@given(n=st.integers(min_value=1, max_value=15))
def test_adding_more_vulnerable_assets_never_increases_score(n: int) -> None:
    assets = [
        CryptoAsset(
            asset_type=AssetType.ALGORITHM,
            name=f"RSA-{i}",
            algorithm="rsa",
            primitive=CryptoPrimitive.PKE,
            quantum_status=QuantumStatus.VULNERABLE,
            location=Location(host=f"h{i}.example.com", port=443),
        )
        for i in range(n)
    ]
    score_n = compute_quantum_readiness(assets).score
    score_n_plus_1 = compute_quantum_readiness(assets + [assets[0]]).score
    assert score_n_plus_1 <= score_n


def test_vuln_risk_and_graph() -> None:
    f = Finding(
        type=FindingType.VULN,
        title="IDOR on /api/orders",
        description="Unauthenticated access",
        severity=Severity.HIGH,
        cvss_v4=8.0,
        epss=0.5,
        location=Location(url="https://example.com/api/orders"),
        source_tool="agent",
        validated=True,
    )
    assert compute_vulnerability_risk(f) == 6.0
    graph = build_risk_graph([f], [])
    assert len(graph.nodes) == 2
    assert len(graph.edges) == 1

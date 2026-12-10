"""Unified Risk Graph: nodes = assets/findings, edges = enables/exposes/depends_on."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from kavach_core.models import CryptoAsset, Finding


@dataclass(frozen=True)
class RiskNode:
    id: str
    kind: Literal["crypto_asset", "finding", "location"]
    label: str
    severity: str = "info"


@dataclass(frozen=True)
class RiskEdge:
    source: str
    target: str
    relation: Literal["enables", "exposes", "depends_on"]


@dataclass
class RiskGraph:
    nodes: list[RiskNode] = field(default_factory=list)
    edges: list[RiskEdge] = field(default_factory=list)


def build_risk_graph(
    findings: list[Finding],
    crypto_assets: list[CryptoAsset],
) -> RiskGraph:
    """Construct a unified risk graph linking locations, crypto assets, and findings."""
    nodes: dict[str, RiskNode] = {}
    edges: list[RiskEdge] = []

    for asset in crypto_assets:
        loc_uri = asset.location.to_uri()
        loc_id = f"loc:{loc_uri}"
        if loc_id not in nodes:
            nodes[loc_id] = RiskNode(id=loc_id, kind="location", label=loc_uri)
        asset_id = f"asset:{asset.id}"
        nodes[asset_id] = RiskNode(
            id=asset_id,
            kind="crypto_asset",
            label=f"{asset.name} ({asset.quantum_status.value})",
            severity="high" if asset.quantum_status.value == "vulnerable" else "info",
        )
        edges.append(RiskEdge(source=loc_id, target=asset_id, relation="depends_on"))

    for finding in findings:
        loc_uri = finding.location.to_uri()
        loc_id = f"loc:{loc_uri}"
        if loc_id not in nodes:
            nodes[loc_id] = RiskNode(id=loc_id, kind="location", label=loc_uri)
        f_id = f"finding:{finding.id}"
        nodes[f_id] = RiskNode(
            id=f_id,
            kind="finding",
            label=finding.title,
            severity=finding.severity.value,
        )
        edges.append(RiskEdge(source=f_id, target=loc_id, relation="exposes"))

    return RiskGraph(nodes=list(nodes.values()), edges=edges)

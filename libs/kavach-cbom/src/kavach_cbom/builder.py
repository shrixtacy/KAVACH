"""Build CycloneDX 1.6 CBOM JSON from discovered CryptoAssets."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from kavach_core.enums import QuantumStatus
from kavach_core.models import CryptoAsset
from kavach_core.schema_version import CBOM_SPEC_VERSION


def _to_component(asset: CryptoAsset) -> dict[str, Any]:
    loc_uri = asset.location.to_uri()
    bom_ref = f"crypto/{asset.asset_type}/{asset.algorithm.lower()}@{loc_uri}"
    quantum_vuln = asset.quantum_status in (
        QuantumStatus.VULNERABLE,
        QuantumStatus.BROKEN_CLASSICALLY,
    )

    crypto_props: dict[str, Any] = {
        "assetType": asset.asset_type.value,
        "algorithmProperties": {
            "primitive": asset.primitive.value,
            "parameterSetIdentifier": asset.parameter_set or "unspecified",
            "nistQuantumSecurityLevel": asset.nist_quantum_security_level,
        },
    }

    return {
        "type": "cryptographic-asset",
        "name": asset.name,
        "bom-ref": bom_ref,
        "cryptoProperties": crypto_props,
        "properties": [
            {"name": "kavach:quantum_status", "value": asset.quantum_status.value},
            {"name": "kavach:quantum_vulnerable", "value": str(quantum_vuln).lower()},
            {"name": "kavach:location", "value": loc_uri},
            {"name": "kavach:internet_facing", "value": str(asset.internet_facing).lower()},
        ],
    }


def build_cbom(
    assets: list[CryptoAsset],
    *,
    target_name: str,
    tool_version: str = "0.1.0",
) -> dict[str, Any]:
    """Build a CycloneDX 1.6 CBOM document."""
    seen_refs: set[str] = set()
    components: list[dict[str, Any]] = []
    for asset in assets:
        comp = _to_component(asset)
        if comp["bom-ref"] not in seen_refs:
            seen_refs.add(comp["bom-ref"])
            components.append(comp)

    return {
        "bomFormat": "CycloneDX",
        "specVersion": CBOM_SPEC_VERSION,
        "serialNumber": f"urn:uuid:{uuid4()}",
        "version": 1,
        "metadata": {
            "timestamp": datetime.now(UTC).isoformat(),
            "tools": {
                "components": [
                    {
                        "type": "application",
                        "name": "kavach",
                        "version": tool_version,
                    }
                ]
            },
            "component": {
                "type": "application",
                "name": target_name,
            },
        },
        "components": components,
    }

"""Validate CycloneDX 1.6 CBOM structure."""

from __future__ import annotations

from typing import Any

from kavach_core.schema_version import CBOM_SPEC_VERSION


def validate_cbom(doc: dict[str, Any]) -> list[str]:
    """Return a list of validation errors; empty list means valid."""
    errors: list[str] = []
    if doc.get("bomFormat") != "CycloneDX":
        errors.append("bomFormat must be 'CycloneDX'")
    if doc.get("specVersion") != CBOM_SPEC_VERSION:
        errors.append(f"specVersion must be '{CBOM_SPEC_VERSION}'")
    if not isinstance(doc.get("components"), list):
        errors.append("components must be a list")
        return errors

    for idx, comp in enumerate(doc["components"]):
        if comp.get("type") != "cryptographic-asset":
            errors.append(f"component[{idx}].type must be 'cryptographic-asset'")
        if not comp.get("name"):
            errors.append(f"component[{idx}].name is required")
        if "cryptoProperties" not in comp:
            errors.append(f"component[{idx}].cryptoProperties is required")
    return errors

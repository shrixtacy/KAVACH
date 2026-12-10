"""Unit tests for kavach-scanners registry, repo scanner, and normalizer."""

from pathlib import Path

import pytest

from kavach_scanners import ScanContext, ScannerRegistry, deduplicate_findings, normalize_raw_finding


def test_registry_lists_builtin_scanners() -> None:
    reg = ScannerRegistry()
    names = reg.list_names()
    assert {"tls", "repo", "web", "deps", "secrets", "ssh"}.issubset(set(names))


@pytest.mark.asyncio
async def test_repo_scanner_detects_rsa_keygen(tmp_path: Path) -> None:
    sample = tmp_path / "app.py"
    sample.write_text("key = rsa.generate_private_key(public_exponent=65537, key_size=2048)\n")

    reg = ScannerRegistry()
    scanner = reg.get("repo")
    ctx = ScanContext(target_value=str(tmp_path))
    findings = []
    async for raw in scanner.run(ctx):
        findings.append(normalize_raw_finding(raw, ctx))

    assert len(findings) == 1
    assert findings[0].quantum_relevance is True
    assert len(deduplicate_findings(findings + findings)) == 1

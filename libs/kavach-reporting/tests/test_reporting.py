"""Tests for report builders (Markdown, HTML escaping, SARIF, CSV)."""

import json

from kavach_core import Finding, FindingType, Location, ScanKind, ScanMode, ScanResult, Severity
from kavach_reporting import render_csv, render_html, render_markdown, render_sarif
from kavach_scoring import compute_quantum_readiness


def test_render_reports_and_html_escaping() -> None:
    finding = Finding(
        type=FindingType.VULN,
        title="<script>alert(1)</script>",
        description="XSS test",
        severity=Severity.HIGH,
        location=Location(url="https://example.com"),
        source_tool="kavach-web",
    )
    result = ScanResult(
        target_value="example.com",
        kind=ScanKind.FULL,
        mode=ScanMode.PASSIVE,
        findings=[finding],
    )
    score = compute_quantum_readiness([])

    md = render_markdown(result, score)
    assert "Quantum Readiness Score" in md

    html_out = render_html(result, score)
    assert "<script>alert(1)</script>" not in html_out
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html_out

    sarif = json.loads(render_sarif(result))
    assert sarif["version"] == "2.1.0"
    assert len(sarif["runs"][0]["results"]) == 1

    csv_out = render_csv(result)
    assert "kavach-web" in csv_out

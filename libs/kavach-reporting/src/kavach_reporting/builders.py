"""Report builders: Markdown, HTML (escaped), SARIF 2.1.0, and CSV."""

from __future__ import annotations

import csv
import html
import io
import json
from typing import Any

from kavach_core.models import ScanResult
from kavach_core.schema_version import SARIF_VERSION
from kavach_scoring import QuantumReadinessReport


def render_markdown(result: ScanResult, score: QuantumReadinessReport) -> str:
    lines = [
        f"# KAVACH Security & Quantum-Readiness Report: `{result.target_value}`",
        "",
        f"- **Quantum Readiness Score**: **{score.score}/100** (Grade `{score.grade}`)",
        f"- **Total Crypto Assets**: {score.total_assets} "
        f"(Vulnerable: {score.vulnerable_assets}, Weakened: {score.weakened_assets}, Safe: {score.safe_assets})",
        f"- **Total Findings**: {len(result.findings)}",
        "",
        "## Top Score Contributors",
    ]
    for c in score.contributors:
        lines.append(f"- `{c.asset_name}` ({c.quantum_status}) at `{c.location}` — weight `{c.weight}`")

    lines.extend(["", "## Findings", ""])
    for f in result.findings:
        lines.append(f"### [{f.severity.value.upper()}] {f.title}")
        lines.append(f"- **Location**: `{f.location.to_uri()}`")
        lines.append(f"- **Tool**: `{f.source_tool}` | **Validated**: `{f.validated}`")
        lines.append(f"- **Description**: {f.description}")
        if f.remediation:
            lines.append(f"- **Remediation**: {f.remediation.summary}")
        lines.append("")
    return "\n".join(lines)


def render_html(result: ScanResult, score: QuantumReadinessReport) -> str:
    target_esc = html.escape(result.target_value)
    rows = "\n".join(
        f"<tr><td>{html.escape(f.severity.value.upper())}</td>"
        f"<td>{html.escape(f.title)}</td>"
        f"<td><code>{html.escape(f.location.to_uri())}</code></td>"
        f"<td>{html.escape(f.source_tool)}</td></tr>"
        for f in result.findings
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>KAVACH Report — {target_esc}</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 2rem; color: #0f172a; }}
  .score {{ font-size: 2rem; font-weight: 700; color: #0284c7; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 1rem; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 0.5rem; text-align: left; }}
  th {{ background: #f1f5f9; }}
</style>
</head>
<body>
  <h1>KAVACH Quantum-Readiness &amp; Pentest Report</h1>
  <p>Target: <strong>{target_esc}</strong></p>
  <p class="score">Quantum Readiness Score: {score.score}/100 (Grade {html.escape(score.grade)})</p>
  <table>
    <thead><tr><th>Severity</th><th>Title</th><th>Location</th><th>Tool</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
</body>
</html>
"""


def render_sarif(result: ScanResult) -> str:
    results: list[dict[str, Any]] = []
    for f in result.findings:
        level = "error" if f.severity.value in ("critical", "high") else "warning"
        results.append(
            {
                "ruleId": f.fingerprint[:12],
                "level": level,
                "message": {"text": f"{f.title}: {f.description}"},
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {"uri": f.location.to_uri()},
                            "region": {"startLine": f.location.line_start or 1},
                        }
                    }
                ],
            }
        )

    sarif = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": SARIF_VERSION,
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "KAVACH",
                        "version": "0.1.0",
                    }
                },
                "results": results,
            }
        ],
    }
    return json.dumps(sarif, indent=2)


def render_csv(result: ScanResult) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "type", "severity", "title", "location", "source_tool", "validated"])
    for f in result.findings:
        writer.writerow(
            [
                str(f.id),
                f.type.value,
                f.severity.value,
                f.title,
                f.location.to_uri(),
                f.source_tool,
                str(f.validated),
            ]
        )
    return buf.getvalue()

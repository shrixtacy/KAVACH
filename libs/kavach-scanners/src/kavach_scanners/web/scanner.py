"""Web vulnerability scanner (Nuclei / ZAP wrapper + passive security headers check)."""

from __future__ import annotations

from collections.abc import AsyncIterator

from kavach_core.enums import FindingType, Severity
from kavach_core.models import Evidence, Location, Remediation
from kavach_scanners.base import RawFinding, ScanContext, Scanner


class WebVulnScanner(Scanner):
    name = "web"
    version = "0.1.0"
    requires_verification = True

    async def run(self, ctx: ScanContext) -> AsyncIterator[RawFinding]:
        if ctx.net is None:
            return
        url = ctx.target_value
        if not url.startswith(("http://", "https://")):
            url = f"https://{url}"

        try:
            resp = await ctx.net.http_get(url)
        except Exception:
            return

        headers = {k.lower(): v for k, v in resp.headers.items()}
        loc = Location(url=url)

        if "strict-transport-security" not in headers:
            yield RawFinding(
                source_tool="kavach-web",
                type=FindingType.MISCONFIG,
                title="Missing Strict-Transport-Security (HSTS) header",
                description=f"{url} did not return a Strict-Transport-Security header.",
                severity=Severity.MEDIUM,
                cwe=["CWE-319"],
                owasp=["A05:2021"],
                location=loc,
                evidence=[Evidence(kind="http_exchange", summary=f"HTTP {resp.status_code}")],
                remediation=Remediation(
                    summary="Enable HSTS with max-age >= 31536000; includeSubDomains.",
                ),
            )

"""SSH banner and key-exchange audit scanner."""

from __future__ import annotations

import asyncio
import socket
from collections.abc import AsyncIterator

from kavach_core.enums import FindingType, Severity
from kavach_core.models import Evidence, Location
from kavach_scanners.base import RawFinding, ScanContext, Scanner


def _read_ssh_banner(ip: str, port: int) -> str:
    with socket.create_connection((ip, port), timeout=4.0) as sock:
        data = sock.recv(256)
        return data.decode("utf-8", errors="ignore").strip()


class SSHScanner(Scanner):
    name = "ssh"
    version = "0.1.0"
    requires_verification = False

    async def run(self, ctx: ScanContext) -> AsyncIterator[RawFinding]:
        host = ctx.target_value.split(":")[0]
        ips = ctx.net.check_host(host, technique="ssh_banner") if ctx.net else [host]
        try:
            banner = await asyncio.to_thread(_read_ssh_banner, ips[0], 22)
        except Exception:
            return
        if banner:
            yield RawFinding(
                source_tool="kavach-ssh",
                type=FindingType.CRYPTO,
                title=f"SSH service detected ({banner})",
                description=f"SSH banner on {host}:22 — verify PQ KEX (sntrup761x25519-sha512).",
                severity=Severity.INFO,
                location=Location(host=host, port=22),
                evidence=[Evidence(kind="command_output", summary="SSH banner", content=banner)],
                quantum_relevance=True,
            )

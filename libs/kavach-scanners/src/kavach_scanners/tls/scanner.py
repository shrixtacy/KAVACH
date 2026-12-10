"""TLS & Post-Quantum Handshake Scanner (passive)."""

from __future__ import annotations

import asyncio
import shutil
import socket
import ssl
from collections.abc import AsyncIterator
from typing import Any

from kavach_core.enums import (
    AssetType,
    CryptoPrimitive,
    FindingType,
    QuantumStatus,
    Severity,
)
from kavach_core.models import CryptoAsset, Evidence, Location, Remediation
from kavach_scanners.base import RawFinding, ScanContext, Scanner


def _classify_cipher_pqc(cipher_name: str, pq_group: str | None) -> tuple[QuantumStatus, int]:
    if pq_group and "MLKEM" in pq_group.upper():
        return QuantumStatus.SAFE_HYBRID, 3
    upper = cipher_name.upper()
    if "RSA" in upper or "ECDHE" in upper or "DHE" in upper:
        return QuantumStatus.VULNERABLE, 0
    return QuantumStatus.WEAKENED, 1


async def _probe_pq_group(host: str, port: int) -> str | None:
    """Probe if server negotiates X25519MLKEM768 using OpenSSL CLI if available."""
    openssl_bin = shutil.which("openssl")
    if not openssl_bin:
        return None
    try:
        proc = await asyncio.create_subprocess_exec(
            openssl_bin,
            "s_client",
            "-connect",
            f"{host}:{port}",
            "-servername",
            host,
            "-groups",
            "X25519MLKEM768",
            "-brief",
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=6.0)
        output = stdout.decode("utf-8", errors="ignore")
        for line in output.splitlines():
            if "Negotiated TLS1.3 group:" in line or "Server Temp Key:" in line:
                if "X25519MLKEM768" in line or "MLKEM" in line.upper():
                    return "X25519MLKEM768"
    except Exception:
        return None
    return None


def _sync_tls_inspect(ip: str, host: str, port: int) -> dict[str, Any]:
    ctx = ssl.create_default_context()
    with socket.create_connection((ip, port), timeout=6.0) as sock, ctx.wrap_socket(
        sock, server_hostname=host
    ) as ssock:
        cipher = ssock.cipher()
        version = ssock.version()
        cert = ssock.getpeercert()
        return {
            "version": version or "unknown",
            "cipher": cipher[0] if cipher else "unknown",
            "bits": cipher[2] if cipher else 0,
            "subject": dict(x[0] for x in cert.get("subject", ())) if cert else {},
            "issuer": dict(x[0] for x in cert.get("issuer", ())) if cert else {},
            "notAfter": cert.get("notAfter", "") if cert else "",
        }


class TLSScanner(Scanner):
    name = "tls"
    version = "0.1.0"
    requires_verification = False

    async def run(self, ctx: ScanContext) -> AsyncIterator[RawFinding]:
        host = ctx.target_value.replace("https://", "").replace("http://", "").split("/")[0]
        host = host.split(":")[0]

        for port in ctx.ports:
            ips = ctx.net.check_host(host, technique="tls_probe") if ctx.net else [host]
            target_ip = ips[0]
            try:
                info = await asyncio.to_thread(_sync_tls_inspect, target_ip, host, port)
            except Exception as exc:
                yield RawFinding(
                    source_tool="kavach-tls",
                    type=FindingType.MISCONFIG,
                    title=f"TLS handshake failed on {host}:{port}",
                    description=f"Could not complete TLS handshake: {exc}",
                    severity=Severity.INFO,
                    location=Location(host=host, port=port),
                )
                continue

            pq_group = await _probe_pq_group(host, port)
            loc = Location(host=host, port=port)
            cipher_name = str(info["cipher"])
            tls_version = str(info["version"])
            q_status, nist_level = _classify_cipher_pqc(cipher_name, pq_group)

            if pq_group:
                yield RawFinding(
                    source_tool="kavach-tls",
                    type=FindingType.CRYPTO,
                    title=f"Hybrid PQ TLS group negotiated ({pq_group})",
                    description=(
                        f"{host}:{port} negotiated {pq_group} over {tls_version} "
                        f"with cipher {cipher_name}."
                    ),
                    severity=Severity.INFO,
                    location=loc,
                    quantum_relevance=True,
                    crypto_asset=CryptoAsset(
                        target_id=ctx.target_id,
                        scan_id=ctx.scan_id,
                        asset_type=AssetType.ALGORITHM,
                        name=pq_group,
                        algorithm="x25519mlkem768",
                        primitive=CryptoPrimitive.KEM,
                        parameter_set="768",
                        quantum_status=QuantumStatus.SAFE_HYBRID,
                        nist_quantum_security_level=3,
                        location=loc,
                    ),
                )
            else:
                yield RawFinding(
                    source_tool="kavach-tls",
                    type=FindingType.CRYPTO,
                    title=f"Classical-only TLS key exchange on {host}:{port}",
                    description=(
                        f"{host}:{port} uses {tls_version} ({cipher_name}) without hybrid "
                        "post-quantum key exchange (X25519MLKEM768). Vulnerable to "
                        "Harvest-Now-Decrypt-Later (HNDL) attacks."
                    ),
                    severity=Severity.HIGH,
                    cwe=["CWE-327"],
                    location=loc,
                    quantum_relevance=True,
                    evidence=[
                        Evidence(
                            kind="tls_handshake",
                            summary=f"{tls_version} / {cipher_name}",
                            content=str(info),
                        )
                    ],
                    remediation=Remediation(
                        summary="Enable hybrid post-quantum TLS (X25519MLKEM768).",
                        steps=[
                            "Upgrade TLS terminator to OpenSSL 3.5+ or deploy kavach pq-gateway.",
                            "Configure groups: X25519MLKEM768:X25519:secp256r1.",
                        ],
                        replacement_algorithms=["X25519MLKEM768"],
                    ),
                    crypto_asset=CryptoAsset(
                        target_id=ctx.target_id,
                        scan_id=ctx.scan_id,
                        asset_type=AssetType.ALGORITHM,
                        name=cipher_name,
                        algorithm="ecdh" if "ECDHE" in cipher_name.upper() else "rsa",
                        primitive=CryptoPrimitive.KEY_AGREEMENT,
                        parameter_set=str(info["bits"]),
                        quantum_status=q_status,
                        nist_quantum_security_level=nist_level,
                        location=loc,
                    ),
                )

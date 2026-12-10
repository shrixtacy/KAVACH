"""Centralized ScopeGuard: SSRF defense, DNS-rebinding protection, and scope enforcement."""

from __future__ import annotations

import ipaddress
import socket
from collections.abc import Callable
from dataclasses import dataclass, field
from uuid import UUID

from kavach_core.enums import ScanMode, VerificationStatus
from kavach_core.errors import ScopeViolationError, VerificationRequiredError
from kavach_policy.audit import AuditLog

BLOCKED_NETWORKS: tuple[ipaddress.IPv4Network | ipaddress.IPv6Network, ...] = (
    ipaddress.ip_network("0.0.0.0/8"),
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("100.64.0.0/10"),
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("169.254.0.0/16"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.0.0.0/24"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("224.0.0.0/4"),
    ipaddress.ip_network("240.0.0.0/4"),
    ipaddress.ip_network("::1/128"),
    ipaddress.ip_network("::/128"),
    ipaddress.ip_network("fc00::/7"),
    ipaddress.ip_network("fe80::/10"),
    ipaddress.ip_network("ff00::/8"),
)

DEFAULT_ALLOWED_TECHNIQUES: frozenset[str] = frozenset(
    {
        "tls_probe",
        "cert_inspect",
        "http_get",
        "http_head",
        "http_options",
        "dns_lookup",
        "ssh_banner",
        "repo_static",
    }
)


@dataclass
class ScopePolicy:
    allowed_hosts: set[str] = field(default_factory=set)
    allow_private_ips: bool = False
    allowlisted_cidrs: list[ipaddress.IPv4Network | ipaddress.IPv6Network] = field(
        default_factory=list
    )
    allowed_techniques: set[str] = field(default_factory=lambda: set(DEFAULT_ALLOWED_TECHNIQUES))
    max_requests: int = 200
    rate_limit_per_second: float = 10.0


class ScopeGuard:
    """Single choke point that every network-touching component must pass through."""

    def __init__(
        self,
        policy: ScopePolicy,
        *,
        audit_log: AuditLog | None = None,
        resolver: Callable[[str], list[str]] | None = None,
    ) -> None:
        self.policy = policy
        self.audit_log = audit_log or AuditLog()
        self._resolver = resolver or self._default_resolve
        self._killed_scans: set[UUID] = set()
        self._killed_tenants: set[UUID] = set()
        self._request_count = 0

    @staticmethod
    def _default_resolve(hostname: str) -> list[str]:
        infos = socket.getaddrinfo(hostname, None, proto=socket.IPPROTO_TCP)
        return sorted({info[4][0] for info in infos})

    def kill_scan(self, scan_id: UUID) -> None:
        self._killed_scans.add(scan_id)

    def kill_tenant(self, tenant_id: UUID) -> None:
        self._killed_tenants.add(tenant_id)

    def is_ip_blocked(self, ip_str: str) -> bool:
        try:
            addr = ipaddress.ip_address(ip_str)
        except ValueError:
            return True

        if self.policy.allow_private_ips:
            return False

        for allowed in self.policy.allowlisted_cidrs:
            if addr in allowed:
                return False

        if addr.is_private or addr.is_loopback or addr.is_link_local or addr.is_multicast:
            return True
        if addr.is_reserved or addr.is_unspecified:
            return True

        return any(addr in net for net in BLOCKED_NETWORKS)

    def check_scan_authorized(
        self,
        *,
        scan_id: UUID | None = None,
        tenant_id: UUID | None = None,
        mode: ScanMode,
        verification_status: VerificationStatus,
    ) -> None:
        if scan_id and scan_id in self._killed_scans:
            raise ScopeViolationError(f"Scan {scan_id} has been terminated by kill switch.")
        if tenant_id and tenant_id in self._killed_tenants:
            raise ScopeViolationError(f"Tenant {tenant_id} has been terminated by kill switch.")
        if (
            mode in (ScanMode.ACTIVE, ScanMode.INTRUSIVE)
            and verification_status != VerificationStatus.VERIFIED
        ):
            raise VerificationRequiredError(
                f"Scan mode '{mode}' requires verified target ownership."
            )

    def validate_target_host(
        self,
        host: str,
        *,
        technique: str = "tls_probe",
        actor: str = "worker",
        scan_id: UUID | None = None,
        tenant_id: UUID | None = None,
    ) -> list[str]:
        """Validate host against scope, technique allowlist, and SSRF rules (re-resolving DNS)."""
        if scan_id and scan_id in self._killed_scans:
            raise ScopeViolationError(f"Scan {scan_id} killed.")
        if tenant_id and tenant_id in self._killed_tenants:
            raise ScopeViolationError(f"Tenant {tenant_id} killed.")
        if technique not in self.policy.allowed_techniques:
            raise ScopeViolationError(f"Technique '{technique}' is not in allowlist.")

        normalized_host = host.strip().lower().rstrip(".")
        if self.policy.allowed_hosts and normalized_host not in self.policy.allowed_hosts:
            raise ScopeViolationError(f"Host '{normalized_host}' is outside allowed scope.")

        if self._request_count >= self.policy.max_requests:
            raise ScopeViolationError("Max request budget exceeded.")
        self._request_count += 1

        # If host is already a literal IP, validate directly
        try:
            ipaddress.ip_address(normalized_host)
            resolved_ips = [normalized_host]
        except ValueError:
            try:
                resolved_ips = self._resolver(normalized_host)
            except OSError as exc:
                raise ScopeViolationError(
                    f"DNS resolution failed for '{normalized_host}': {exc}"
                ) from exc

        if not resolved_ips:
            raise ScopeViolationError(f"No IP addresses resolved for '{normalized_host}'.")

        for ip in resolved_ips:
            if self.is_ip_blocked(ip):
                raise ScopeViolationError(
                    f"Resolved IP '{ip}' for '{normalized_host}' is in a blocked/private range."
                )

        self.audit_log.append(
            actor=actor,
            action="network_connect_allowed",
            target=normalized_host,
            tool=technique,
            payload=",".join(resolved_ips),
        )
        return resolved_ips

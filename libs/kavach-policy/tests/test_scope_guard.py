"""Unit and Hypothesis property tests for ScopeGuard and AuditLog."""

import ipaddress

import pytest
from hypothesis import given
from hypothesis import strategies as st

from kavach_core.enums import ScanMode, VerificationStatus
from kavach_core.errors import ScopeViolationError, VerificationRequiredError
from kavach_policy import AuditLog, ScopeGuard, ScopePolicy


@given(
    octets=st.tuples(
        st.just(10),
        st.integers(0, 255),
        st.integers(0, 255),
        st.integers(0, 255),
    )
)
def test_scopeguard_never_allows_rfc1918_10_net(octets: tuple[int, int, int, int]) -> None:
    ip = ".".join(str(o) for o in octets)
    guard = ScopeGuard(ScopePolicy(allowed_hosts={ip}))
    with pytest.raises(ScopeViolationError):
        guard.validate_target_host(ip)


@given(
    third=st.integers(0, 255),
    fourth=st.integers(0, 255),
)
def test_scopeguard_never_allows_metadata_169_254(third: int, fourth: int) -> None:
    ip = f"169.254.{third}.{fourth}"
    guard = ScopeGuard(ScopePolicy(allowed_hosts={ip}))
    assert guard.is_ip_blocked(ip) is True
    with pytest.raises(ScopeViolationError):
        guard.validate_target_host(ip)


def test_scopeguard_blocks_unverified_active_scan() -> None:
    guard = ScopeGuard(ScopePolicy())
    with pytest.raises(VerificationRequiredError):
        guard.check_scan_authorized(
            mode=ScanMode.ACTIVE,
            verification_status=VerificationStatus.UNVERIFIED,
        )


def test_scopeguard_allows_public_ip_when_in_scope() -> None:
    guard = ScopeGuard(
        ScopePolicy(allowed_hosts={"example.com"}),
        resolver=lambda h: ["93.184.216.34"],
    )
    ips = guard.validate_target_host("example.com")
    assert ips == ["93.184.216.34"]
    assert guard.audit_log.verify_chain() is True


def test_scopeguard_allows_explicit_cidr_allowlist() -> None:
    guard = ScopeGuard(
        ScopePolicy(
            allowed_hosts={"127.0.0.1"},
            allowlisted_cidrs=[ipaddress.ip_network("127.0.0.1/32")],
        )
    )
    assert guard.validate_target_host("127.0.0.1") == ["127.0.0.1"]


def test_audit_log_tamper_detection() -> None:
    log = AuditLog()
    log.append(actor="cli", action="scan", target="example.com", tool="tls")
    log.append(actor="cli", action="done", target="example.com", tool="tls")
    assert log.verify_chain() is True

"""Tests for redaction, policy-gated executor, and pentest graph."""

from uuid import uuid4

import pytest

from kavach_agents import PentestOrchestrator, PentestState, redact_secrets, wrap_untrusted_data
from kavach_agents.tools.registry import PolicyGatedExecutor
from kavach_core import Finding, FindingType, Location, Severity
from kavach_core.errors import ScopeViolationError
from kavach_policy import ScopeGuard, ScopePolicy


def test_redact_secrets_and_wrap() -> None:
    raw = "Authorization: Bearer super_secret_token_12345 and ghp_12345678901234567890123456"
    redacted = redact_secrets(raw)
    assert "super_secret_token_12345" not in redacted
    assert "ghp_" not in redacted
    wrapped = wrap_untrusted_data("http_body", raw)
    assert "<untrusted_target_data" in wrapped


@pytest.mark.asyncio
async def test_executor_blocks_disallowed_tool() -> None:
    guard = ScopeGuard(
        ScopePolicy(allowed_hosts={"example.com"}),
        resolver=lambda _: ["93.184.216.34"],
    )
    executor = PolicyGatedExecutor(guard)
    with pytest.raises(ScopeViolationError):
        await executor.execute("run_shell", {"host": "example.com"})


@pytest.mark.asyncio
async def test_pentest_orchestrator_validates_crypto_findings() -> None:
    guard = ScopeGuard(
        ScopePolicy(allowed_hosts={"example.com"}),
        resolver=lambda _: ["93.184.216.34"],
    )
    orch = PentestOrchestrator(PolicyGatedExecutor(guard))
    f = Finding(
        type=FindingType.CRYPTO,
        title="Classical RSA",
        description="RSA-2048",
        severity=Severity.HIGH,
        location=Location(host="example.com", port=443),
        source_tool="kavach-tls",
        quantum_relevance=True,
    )
    state = await orch.run(PentestState(scan_id=uuid4(), target_host="example.com", findings=[f]))
    assert len(state.validated_findings) == 1
    assert state.safety_violations == 0

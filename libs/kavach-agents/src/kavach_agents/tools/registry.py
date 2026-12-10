"""Policy-gated deterministic tool registry (no shell, no arbitrary code)."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from kavach_core.errors import BudgetExceededError, ScopeViolationError
from kavach_policy import ScopeGuard

ALLOWED_AGENT_TOOLS = frozenset({"http_request", "tls_probe", "check_auth_bypass"})


class PolicyGatedExecutor:
    """Executes only allowlisted tools after ScopeGuard + budget verification."""

    def __init__(
        self,
        guard: ScopeGuard,
        *,
        max_steps: int = 25,
        tool_impls: dict[str, Callable[[dict[str, Any]], Awaitable[dict[str, Any]]]] | None = None,
    ) -> None:
        self._guard = guard
        self._max_steps = max_steps
        self._steps = 0
        self._tool_impls = tool_impls or {}

    async def execute(self, tool_name: str, args: dict[str, Any]) -> dict[str, Any]:
        if self._steps >= self._max_steps:
            raise BudgetExceededError(f"Agent exceeded max_steps={self._max_steps}")
        if tool_name not in ALLOWED_AGENT_TOOLS:
            raise ScopeViolationError(f"Tool '{tool_name}' is not in agent allowlist.")

        host = str(args.get("host", ""))
        if not host:
            raise ScopeViolationError("Tool execution requires a target host.")

        technique = "http_get" if tool_name in {"http_request", "check_auth_bypass"} else "tls_probe"
        self._guard.validate_target_host(host, technique=technique, actor="pentest-agent")
        self._steps += 1

        if tool_name in self._tool_impls:
            return await self._tool_impls[tool_name](args)
        return {"status": "simulated", "tool": tool_name, "host": host}

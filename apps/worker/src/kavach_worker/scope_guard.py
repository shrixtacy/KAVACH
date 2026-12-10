"""Worker-side ScopeGuard adapter (zero-trust: no DB credentials)."""

from kavach_policy import ScopeGuard, ScopePolicy


def build_worker_guard(allowed_hosts: set[str], *, allow_private_ips: bool = False) -> ScopeGuard:
    return ScopeGuard(
        ScopePolicy(allowed_hosts=allowed_hosts, allow_private_ips=allow_private_ips)
    )

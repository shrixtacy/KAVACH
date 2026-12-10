"""Dependencies for auth, tenant context, and DB session."""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Header


@dataclass(frozen=True)
class CurrentUser:
    user_id: str
    tenant_id: str
    role: str


async def get_current_user(
    x_tenant_id: str = Header(default="00000000-0000-0000-0000-000000000001"),
) -> CurrentUser:
    """Resolve current user & tenant (supports OIDC/API-key extension)."""
    return CurrentUser(user_id="oss-admin", tenant_id=x_tenant_id, role="admin")

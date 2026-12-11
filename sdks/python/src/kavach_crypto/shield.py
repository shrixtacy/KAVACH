"""KAVACH Shield Python SDK — Quantum-safe auth, DPoP, and adaptive risk client."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

import httpx


@dataclass
class AuthResult:
    status: str
    access_token: str | None = None
    refresh_token: str | None = None
    mfa_challenge: dict[str, Any] | None = None
    risk: dict[str, Any] | None = None

    @property
    def requires_mfa(self) -> bool:
        return self.status == "requires_mfa"

    @property
    def session_token(self) -> str | None:
        return self.access_token

    def challenge(self) -> dict[str, Any]:
        return self.mfa_challenge or {}


class Shield:
    """Developer-friendly Shield client for FastAPI, Django, and Python services."""

    def __init__(
        self,
        *,
        api_key: str,
        policy: Literal["classical", "hybrid-preferred", "pq-only"] = "hybrid-preferred",
        base_url: str = "http://127.0.0.1:8000",
    ) -> None:
        self.api_key = api_key
        self.policy = policy
        self.base_url = base_url.rstrip("/")

    def authenticate(
        self,
        creds: dict[str, Any],
        *,
        device: dict[str, Any] | None = None,
        token_format: Literal["hybrid_jwt", "opaque"] = "hybrid_jwt",
    ) -> AuthResult:
        payload = {
            "user_id": creds.get("user_id") or creds.get("email") or "anonymous",
            "token_format": token_format,
            "device_known": bool((device or {}).get("known", True)),
            "device_jwk": (device or {}).get("jwk"),
            "impossible_travel": bool((device or {}).get("impossible_travel", False)),
            "velocity_per_min": int((device or {}).get("velocity_per_min", 1)),
            "bot_score": float((device or {}).get("bot_score", 0.0)),
        }
        resp = httpx.post(
            f"{self.base_url}/api/v1/shield/authenticate",
            json=payload,
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=10.0,
        )
        resp.raise_for_status()
        data = resp.json()
        return AuthResult(
            status=data["status"],
            access_token=data.get("access_token"),
            refresh_token=data.get("refresh_token"),
            mfa_challenge=data.get("mfa_challenge"),
            risk=data.get("risk"),
        )

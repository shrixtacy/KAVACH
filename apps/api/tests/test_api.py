"""Integration tests for KAVACH FastAPI control plane."""

import pytest
from httpx import ASGITransport, AsyncClient

from kavach_api.db import Base, engine
from kavach_api.main import app


@pytest.mark.asyncio
async def test_health_and_target_lifecycle() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        r = await client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"

        t = await client.post("/api/v1/targets", json={"type": "domain", "value": "example.com"})
        assert t.status_code == 201
        target_id = t.json()["id"]

        v = await client.post(
            f"/api/v1/targets/{target_id}/verify",
            json={"method": "dns_txt"},
        )
        assert v.status_code == 200
        assert "kavach-verify=" in v.json()["expected_record"]

        rem = await client.post(
            "/api/v1/remediations",
            json={"kind": "nginx", "domain": "example.com"},
        )
        assert rem.status_code == 200
        assert "X25519MLKEM768" in rem.json()["config"]

        key_r = await client.post(
            "/api/v1/shield/api-keys",
            json={"name": "test-app", "policy": "hybrid-preferred"},
        )
        assert key_r.status_code == 200
        assert key_r.json()["api_key"].startswith("kv_live_")

        auth_r = await client.post(
            "/api/v1/shield/authenticate",
            json={"user_id": "alice", "token_format": "hybrid_jwt"},
        )
        assert auth_r.status_code == 200
        assert auth_r.json()["status"] in ("authenticated", "requires_mfa")
        if auth_r.json()["status"] == "authenticated":
            assert auth_r.json()["algorithm"] == "Ed25519+ML-DSA-65"

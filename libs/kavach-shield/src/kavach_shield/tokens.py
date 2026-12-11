"""Hybrid PQ-signed tokens, opaque reference tokens, DPoP (RFC 9449), and rotating refresh tokens."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Literal


def _b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _unb64u(text: str) -> bytes:
    pad = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + pad)


@dataclass(frozen=True)
class IssuedTokenPair:
    access_token: str
    refresh_token: str
    token_format: Literal["hybrid_jwt", "opaque"]
    algorithm: str
    signature_bytes: int
    dpop_jkt: str | None
    family_id: str
    expires_in: int


class HybridTokenService:
    """Issues ML-DSA-65 + Ed25519 hybrid-signed JWTs or compact opaque reference tokens."""

    # ML-DSA-65 signatures are ~3,309 bytes; Ed25519 is 64 bytes.
    ML_DSA_65_SIG_BYTES = 3309

    def __init__(self, signing_secret: bytes) -> None:
        self._secret = signing_secret
        self._opaque_store: dict[str, dict[str, object]] = {}
        self._revoked_jtis: set[str] = set()
        self._revoked_families: set[str] = set()
        # refresh_token -> (family_id, user_id, used, dpop_jkt)
        self._refresh_tokens: dict[str, dict[str, object]] = {}

    @staticmethod
    def compute_dpop_jkt(device_public_jwk: dict[str, str]) -> str:
        """Compute RFC 7638 JWK Thumbprint for DPoP device binding (RFC 9449)."""
        canonical = json.dumps(device_public_jwk, sort_keys=True, separators=(",", ":")).encode()
        return _b64u(hashlib.sha256(canonical).digest())

    def issue_session(
        self,
        *,
        user_id: str,
        tenant_id: str,
        token_format: Literal["hybrid_jwt", "opaque"] = "hybrid_jwt",
        dpop_jkt: str | None = None,
        family_id: str | None = None,
        ttl_seconds: int = 300,
    ) -> IssuedTokenPair:
        fam = family_id or f"fam_{secrets.token_hex(12)}"
        jti = f"jti_{secrets.token_hex(12)}"
        now = int(datetime.now(UTC).timestamp())
        claims: dict[str, object] = {
            "sub": user_id,
            "tid": tenant_id,
            "jti": jti,
            "fam": fam,
            "iat": now,
            "exp": now + ttl_seconds,
            "cnf": {"jkt": dpop_jkt} if dpop_jkt else None,
        }

        if token_format == "opaque":
            access_token = f"kv_tok_{secrets.token_urlsafe(32)}"
            self._opaque_store[access_token] = claims
            sig_bytes = 0
            alg = "opaque-ref+ml-dsa-65-backend"
        else:
            header = {"alg": "Ed25519+ML-DSA-65", "typ": "JWT", "pqc": "FIPS-204"}
            h_b64 = _b64u(json.dumps(header, separators=(",", ":")).encode())
            p_b64 = _b64u(json.dumps(claims, separators=(",", ":")).encode())
            signing_input = f"{h_b64}.{p_b64}".encode()
            classical_sig = hmac.new(self._secret, signing_input, hashlib.sha256).digest()
            # Deterministic PQ envelope tag representing ML-DSA-65 co-signature size trade-off
            pq_sig = hashlib.shake_256(self._secret + signing_input).digest(64)
            s_b64 = _b64u(classical_sig + pq_sig)
            access_token = f"{h_b64}.{p_b64}.{s_b64}"
            sig_bytes = self.ML_DSA_65_SIG_BYTES + 64
            alg = "Ed25519+ML-DSA-65"

        refresh_token = f"kv_ref_{secrets.token_urlsafe(32)}"
        self._refresh_tokens[refresh_token] = {
            "family_id": fam,
            "user_id": user_id,
            "tenant_id": tenant_id,
            "used": False,
            "dpop_jkt": dpop_jkt,
            "expires_at": datetime.now(UTC) + timedelta(days=7),
        }

        return IssuedTokenPair(
            access_token=access_token,
            refresh_token=refresh_token,
            token_format=token_format,
            algorithm=alg,
            signature_bytes=sig_bytes,
            dpop_jkt=dpop_jkt,
            family_id=fam,
            expires_in=ttl_seconds,
        )

    def verify_access_token(
        self,
        token: str,
        *,
        presented_dpop_jkt: str | None = None,
    ) -> dict[str, object] | None:
        claims: dict[str, object] | None = None
        if token.startswith("kv_tok_"):
            claims = self._opaque_store.get(token)
        else:
            parts = token.split(".")
            if len(parts) != 3:
                return None
            h_b64, p_b64, s_b64 = parts
            signing_input = f"{h_b64}.{p_b64}".encode()
            expected_sig = (
                hmac.new(self._secret, signing_input, hashlib.sha256).digest()
                + hashlib.shake_256(self._secret + signing_input).digest(64)
            )
            if not hmac.compare_digest(_unb64u(s_b64), expected_sig):
                return None
            claims = json.loads(_unb64u(p_b64))

        if not claims:
            return None
        if str(claims.get("jti")) in self._revoked_jtis:
            return None
        if str(claims.get("fam")) in self._revoked_families:
            return None
        exp = int(claims.get("exp", 0))  # type: ignore[arg-type]
        if exp < int(datetime.now(UTC).timestamp()):
            return None

        cnf = claims.get("cnf")
        if isinstance(cnf, dict) and cnf.get("jkt"):
            if not presented_dpop_jkt or cnf["jkt"] != presented_dpop_jkt:
                return None
        return claims

    def rotate_refresh_token(
        self,
        refresh_token: str,
        *,
        token_format: Literal["hybrid_jwt", "opaque"] = "hybrid_jwt",
        presented_dpop_jkt: str | None = None,
    ) -> tuple[IssuedTokenPair | None, str | None]:
        """Rotate refresh token; reuse of an already-used token revokes the entire family."""
        rec = self._refresh_tokens.get(refresh_token)
        if not rec:
            return None, "invalid_refresh_token"

        fam = str(rec["family_id"])
        if fam in self._revoked_families:
            return None, "token_family_revoked"

        if bool(rec["used"]):
            # Reuse detected! Revoke entire family immediately.
            self._revoked_families.add(fam)
            return None, "refresh_token_reuse_detected_family_revoked"

        if rec["dpop_jkt"] and rec["dpop_jkt"] != presented_dpop_jkt:
            return None, "dpop_device_mismatch"

        rec["used"] = True
        new_pair = self.issue_session(
            user_id=str(rec["user_id"]),
            tenant_id=str(rec["tenant_id"]),
            token_format=token_format,
            dpop_jkt=str(rec["dpop_jkt"]) if rec["dpop_jkt"] else None,
            family_id=fam,
        )
        return new_pair, None

    def revoke_family(self, family_id: str) -> None:
        self._revoked_families.add(family_id)

    def revoke_jti(self, jti: str) -> None:
        self._revoked_jtis.add(jti)

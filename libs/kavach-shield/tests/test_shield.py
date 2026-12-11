"""Unit tests for KAVACH Shield (tokens, DPoP, reuse detection, PQ envelope, MFA, risk)."""

import os

from kavach_shield import (
    AdaptiveRiskEngine,
    AuthRiskContext,
    HybridTokenService,
    MFASuite,
    OpaqueAuthFlow,
    PQEnvelopeEncryptor,
    SignedAuditLog,
    generate_totp_code,
    hash_password_argon2id,
    verify_password,
    verify_totp_code,
)


def test_hybrid_and_opaque_dpop_tokens_and_reuse_detection() -> None:
    svc = HybridTokenService(b"super-secret-signing-key")
    jkt = svc.compute_dpop_jkt({"kty": "OKP", "crv": "Ed25519", "x": "abc"})

    pair = svc.issue_session(user_id="u1", tenant_id="t1", token_format="hybrid_jwt", dpop_jkt=jkt)
    assert pair.algorithm == "Ed25519+ML-DSA-65"
    assert pair.signature_bytes > 3300

    # DPoP binding rejects wrong device
    assert svc.verify_access_token(pair.access_token, presented_dpop_jkt="wrong") is None
    assert svc.verify_access_token(pair.access_token, presented_dpop_jkt=jkt) is not None

    # Rotate once -> succeeds
    rotated, err = svc.rotate_refresh_token(pair.refresh_token, token_format="opaque", presented_dpop_jkt=jkt)
    assert err is None
    assert rotated is not None
    assert rotated.token_format == "opaque"
    assert rotated.access_token.startswith("kv_tok_")

    # Reuse old refresh token -> revokes entire family!
    reused, err2 = svc.rotate_refresh_token(pair.refresh_token, presented_dpop_jkt=jkt)
    assert reused is None
    assert err2 == "refresh_token_reuse_detected_family_revoked"
    assert svc.verify_access_token(rotated.access_token, presented_dpop_jkt=jkt) is None


def test_pq_envelope_encryption_and_rotation() -> None:
    enc = PQEnvelopeEncryptor({1: os.urandom(32), 2: os.urandom(32)}, active_version=1)
    ct_v1 = enc.encrypt_field("sensitive-ssn-1234")
    assert '"kv":1' in ct_v1
    assert enc.decrypt_field(ct_v1) == "sensitive-ssn-1234"

    enc.active_version = 2
    ct_v2 = enc.rotate_ciphertext(ct_v1)
    assert '"kv":2' in ct_v2
    assert enc.decrypt_field(ct_v2) == "sensitive-ssn-1234"


def test_password_opaque_mfa_and_signed_audit() -> None:
    hashed = hash_password_argon2id("CorrectHorseBatteryStaple!")
    assert verify_password("CorrectHorseBatteryStaple!", hashed) is True

    opaque = OpaqueAuthFlow()
    opaque.register("u1", "pk_client", "env_blob")
    ch = opaque.start_login("u1")
    assert ch is not None

    secret = b"12345678901234567890"
    code = generate_totp_code(secret)
    assert verify_totp_code(secret, code) is True

    mfa = MFASuite()
    assert mfa.allow_sms_fallback is False
    push = mfa.create_push_number_match()
    assert mfa.verify_push_number_match(push.challenge_id, push.expected_number) is True

    audit = SignedAuditLog(b"audit-key")
    audit.append_signed(actor="u1", action="login", target="app")
    assert audit.verify_all() is True


def test_adaptive_risk_tightens_with_scan_findings() -> None:
    engine = AdaptiveRiskEngine()
    clean = engine.evaluate(AuthRiskContext(user_id="u1", tenant_id="t1", device_known=False))
    assert clean.decision == "ALLOW"

    tight = engine.evaluate(
        AuthRiskContext(
            user_id="u1",
            tenant_id="t1",
            device_known=False,
            open_high_critical_vulns=2,
        )
    )
    assert tight.scan_tightened is True
    assert tight.decision in ("STEP_UP_MFA", "BLOCK")

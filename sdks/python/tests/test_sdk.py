"""Tests for kavach-crypto SDK."""

from pathlib import Path

from kavach_crypto import Crypto


def test_crypto_sdk_policy_selection(tmp_path: Path) -> None:
    cfg = tmp_path / "kavach-crypto.yaml"
    cfg.write_text(
        "policy: hybrid-preferred\nkem:\n  primary: ml-kem-768\n  hybrid_with: x25519\n"
    )
    crypto = Crypto.from_config(cfg)
    assert crypto.active_kem_algorithm() == "x25519+ml-kem-768"
    env = crypto.derive_session_envelope(b"session-1")
    assert b"x25519+ml-kem-768" in env

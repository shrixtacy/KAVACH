"""Intentionally quantum-vulnerable demo app for KAVACH testing (RSA-2048 + MD5)."""

import hashlib


def legacy_hash(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()  # noqa: S324


def generate_legacy_rsa() -> str:
    # Simulated RSA-2048 keygen pattern for RepoScanner E2E verification
    return "rsa.generate_private_key(public_exponent=65537, key_size=2048)"

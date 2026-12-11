"""Crypto-agility SDK: apps call intent, not algorithms."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

from kavach_crypto.shield import AuthResult, Shield


@dataclass(frozen=True)
class CryptoPolicyConfig:
    policy: str = "hybrid-preferred"
    kem_primary: str = "ml-kem-768"
    kem_hybrid_with: str = "x25519"
    sig_primary: str = "ml-dsa-65"
    sig_hybrid_with: str = "ecdsa-p256"


class CryptoEnvelope:
    """Self-describing envelope carrying algorithm ID + version for rotation safety."""

    @staticmethod
    def pack(algorithm: str, payload: bytes, version: int = 1) -> bytes:
        header = json.dumps({"alg": algorithm, "v": version}).encode("utf-8")
        return len(header).to_bytes(2, "big") + header + payload


class Crypto:
    """Intent-based cryptographic facade configured by kavach-crypto.yaml."""

    def __init__(self, config: CryptoPolicyConfig) -> None:
        self.config = config

    @classmethod
    def from_config(cls, path: str | Path) -> Crypto:
        data: dict[str, Any] = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        kem = data.get("kem", {})
        sig = data.get("signature", {})
        return cls(
            CryptoPolicyConfig(
                policy=str(data.get("policy", "hybrid-preferred")),
                kem_primary=str(kem.get("primary", "ml-kem-768")),
                kem_hybrid_with=str(kem.get("hybrid_with", "x25519")),
                sig_primary=str(sig.get("primary", "ml-dsa-65")),
                sig_hybrid_with=str(sig.get("hybrid_with", "ecdsa-p256")),
            )
        )

    def active_kem_algorithm(self) -> str:
        if self.config.policy == "pq-only":
            return self.config.kem_primary
        if self.config.policy == "classical":
            return self.config.kem_hybrid_with
        return f"{self.config.kem_hybrid_with}+{self.config.kem_primary}"

    def active_signature_algorithm(self) -> str:
        if self.config.policy == "pq-only":
            return self.config.sig_primary
        if self.config.policy == "classical":
            return self.config.sig_hybrid_with
        return f"{self.config.sig_hybrid_with}+{self.config.sig_primary}"

    def derive_session_envelope(self, context: bytes) -> bytes:
        """Produce a policy-tagged session key-establishment envelope (uses stdlib CSPRNG)."""
        nonce = os.urandom(32)
        tag = hashlib.sha256(nonce + context).digest()
        return CryptoEnvelope.pack(self.active_kem_algorithm(), nonce + tag)

    def sign_envelope(self, message: bytes, key: bytes) -> bytes:
        """Produce a policy-tagged signature/MAC envelope."""
        mac = hmac.new(key, message, hashlib.sha256).digest()
        return CryptoEnvelope.pack(self.active_signature_algorithm(), mac)

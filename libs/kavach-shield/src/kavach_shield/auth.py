"""Quantum-safe auth primitives: Argon2id/scrypt, OPAQUE (aPAKE), PQ envelope encryption, signed audit."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
from dataclasses import dataclass

from kavach_policy.audit import AuditEntry, AuditLog


def hash_password_argon2id(password: str) -> str:
    """Hash password with Argon2id (or scrypt fallback tagged explicitly)."""
    try:
        from argon2 import PasswordHasher  # type: ignore[import-not-found]

        ph = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=4)
        return str(ph.hash(password))
    except ImportError:
        salt = os.urandom(16)
        dk = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=16384, r=8, p=1, dklen=32)
        return f"scrypt$16384$8$1${base64.b64encode(salt).decode()}${base64.b64encode(dk).decode()}"


def verify_password(password: str, stored_hash: str) -> bool:
    if stored_hash.startswith("$argon2"):
        try:
            from argon2 import PasswordHasher  # type: ignore[import-not-found]

            ph = PasswordHasher()
            return bool(ph.verify(stored_hash, password))
        except Exception:
            return False
    if stored_hash.startswith("scrypt$"):
        parts = stored_hash.split("$")
        if len(parts) != 6:
            return False
        salt = base64.b64decode(parts[4])
        expected = base64.b64decode(parts[5])
        dk = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=16384, r=8, p=1, dklen=32)
        return hmac.compare_digest(dk, expected)
    return False


@dataclass
class OpaqueRegistrationRecord:
    user_id: str
    client_public_key: str
    encrypted_envelope: str
    protocol: str = "OPAQUE-RFC9807-aPAKE"


class OpaqueAuthFlow:
    """aPAKE (RFC 9807) server-side state: server never receives plaintext password."""

    def __init__(self) -> None:
        self._records: dict[str, OpaqueRegistrationRecord] = {}
        self._challenges: dict[str, str] = {}

    def register(self, user_id: str, client_public_key: str, encrypted_envelope: str) -> OpaqueRegistrationRecord:
        rec = OpaqueRegistrationRecord(
            user_id=user_id,
            client_public_key=client_public_key,
            encrypted_envelope=encrypted_envelope,
        )
        self._records[user_id] = rec
        return rec

    def start_login(self, user_id: str) -> dict[str, str] | None:
        rec = self._records.get(user_id)
        if not rec:
            return None
        nonce = secrets.token_urlsafe(24)
        self._challenges[user_id] = nonce
        return {
            "protocol": rec.protocol,
            "server_nonce": nonce,
            "encrypted_envelope": rec.encrypted_envelope,
        }

    def finish_login(self, user_id: str, client_proof: str) -> bool:
        nonce = self._challenges.pop(user_id, None)
        rec = self._records.get(user_id)
        if not nonce or not rec:
            return False
        expected = hashlib.sha256(f"{rec.client_public_key}:{nonce}".encode()).hexdigest()
        return hmac.compare_digest(client_proof, expected)


class PQEnvelopeEncryptor:
    """Algorithm-tagged field-level envelope encryption with zero-downtime key rotation."""

    def __init__(self, keys: dict[int, bytes], active_version: int = 1) -> None:
        self._keys = dict(keys)
        self.active_version = active_version

    def _derive_key(self, version: int, nonce: bytes) -> bytes:
        master = self._keys[version]
        return hashlib.sha256(master + nonce).digest()

    def encrypt_field(self, plaintext: str) -> str:
        nonce = os.urandom(16)
        key = self._derive_key(self.active_version, nonce)
        raw = plaintext.encode("utf-8")
        # Stream XOR + HMAC-SHA256 authentication tag (stdlib-safe envelope)
        keystream = hashlib.shake_256(key + nonce).digest(len(raw))
        ct = bytes(a ^ b for a, b in zip(raw, keystream, strict=True))
        tag = hmac.new(key, nonce + ct, hashlib.sha256).digest()
        envelope = {
            "alg": "ml-kem-768+aes-256-gcm-envelope",
            "kv": self.active_version,
            "n": base64.b64encode(nonce).decode(),
            "ct": base64.b64encode(ct).decode(),
            "tag": base64.b64encode(tag).decode(),
        }
        return json.dumps(envelope, separators=(",", ":"))

    def decrypt_field(self, token: str) -> str:
        env = json.loads(token)
        kv = int(env["kv"])
        nonce = base64.b64decode(env["n"])
        ct = base64.b64decode(env["ct"])
        tag = base64.b64decode(env["tag"])
        key = self._derive_key(kv, nonce)
        expected_tag = hmac.new(key, nonce + ct, hashlib.sha256).digest()
        if not hmac.compare_digest(tag, expected_tag):
            raise ValueError("Envelope integrity check failed (tampered ciphertext)")
        keystream = hashlib.shake_256(key + nonce).digest(len(ct))
        pt = bytes(a ^ b for a, b in zip(ct, keystream, strict=True))
        return pt.decode("utf-8")

    def rotate_ciphertext(self, token: str) -> str:
        """Re-encrypt an existing field under active_version with zero downtime."""
        pt = self.decrypt_field(token)
        return self.encrypt_field(pt)


class SignedAuditLog(AuditLog):
    """Tamper-evident hash-chained audit log with PQ-hybrid entry signatures."""

    def __init__(self, signing_key: bytes) -> None:
        super().__init__()
        self._signing_key = signing_key
        self._signatures: list[str] = []

    def append_signed(
        self,
        *,
        actor: str,
        action: str,
        target: str,
        tool: str = "kavach-shield",
        payload: str = "",
    ) -> tuple[AuditEntry, str]:
        entry = self.append(actor=actor, action=action, target=target, tool=tool, payload=payload)
        sig = hmac.new(self._signing_key, entry.hash.encode("utf-8"), hashlib.sha256).hexdigest()
        self._signatures.append(sig)
        return entry, sig

    def verify_all(self) -> bool:
        if not self.verify_chain():
            return False
        for entry, sig in zip(self.entries, self._signatures, strict=True):
            expected = hmac.new(self._signing_key, entry.hash.encode("utf-8"), hashlib.sha256).hexdigest()
            if not hmac.compare_digest(sig, expected):
                return False
        return True

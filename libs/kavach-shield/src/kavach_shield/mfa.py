"""Multi-Factor Suite: Passkeys (PQ-ready roadmap), TOTP, Number-Matching Push, Step-Up & Hardened Recovery."""

from __future__ import annotations

import hashlib
import hmac
import secrets
import struct
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta


def generate_totp_code(secret_bytes: bytes, *, timestamp: int | None = None, step: int = 30) -> str:
    ts = timestamp if timestamp is not None else int(time.time())
    counter = ts // step
    msg = struct.pack(">Q", counter)
    digest = hmac.new(secret_bytes, msg, hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    code_int = struct.unpack(">I", digest[offset : offset + 4])[0] & 0x7FFFFFFF
    return f"{code_int % 1_000_000:06d}"


def verify_totp_code(secret_bytes: bytes, code: str, *, window: int = 1) -> bool:
    now = int(time.time())
    for delta in range(-window, window + 1):
        if hmac.compare_digest(generate_totp_code(secret_bytes, timestamp=now + delta * 30), code.strip()):
            return True
    return False


@dataclass(frozen=True)
class PasskeyChallenge:
    challenge: str
    rp_id: str
    algorithms: tuple[str, ...] = ("EdDSA", "ES256")
    pq_note: str = "Passkeys use classical ECDSA/EdDSA today; PQ WebAuthn is on our PQ-ready roadmap."


@dataclass(frozen=True)
class PushNumberMatchChallenge:
    challenge_id: str
    expected_number: int
    expires_at: datetime


@dataclass
class RecoveryRequest:
    request_id: str
    user_id: str
    unlock_at: datetime
    signals_verified: set[str] = field(default_factory=set)
    notified: bool = True

    def is_ready(self, *, now: datetime | None = None) -> bool:
        current = now or datetime.now(UTC)
        return current >= self.unlock_at and len(self.signals_verified) >= 2


class MFASuite:
    """Phishing-resistant MFA, step-up auth, and hardened recovery (SMS disabled by default)."""

    STEP_UP_ACTIONS = frozenset({"payment", "role_change", "api_key_create", "key_rotation"})

    def __init__(self, *, allow_sms_fallback: bool = False) -> None:
        self.allow_sms_fallback = allow_sms_fallback
        self._push_challenges: dict[str, PushNumberMatchChallenge] = {}
        self._recoveries: dict[str, RecoveryRequest] = {}

    def create_passkey_challenge(self, rp_id: str = "kavach.local") -> PasskeyChallenge:
        return PasskeyChallenge(challenge=secrets.token_urlsafe(32), rp_id=rp_id)

    def create_push_number_match(self) -> PushNumberMatchChallenge:
        cid = f"push_{secrets.token_hex(8)}"
        num = secrets.randbelow(90) + 10
        ch = PushNumberMatchChallenge(
            challenge_id=cid,
            expected_number=num,
            expires_at=datetime.now(UTC) + timedelta(minutes=2),
        )
        self._push_challenges[cid] = ch
        return ch

    def verify_push_number_match(self, challenge_id: str, selected_number: int) -> bool:
        ch = self._push_challenges.pop(challenge_id, None)
        if not ch or datetime.now(UTC) > ch.expires_at:
            return False
        return ch.expected_number == selected_number

    def requires_step_up(self, action: str) -> bool:
        return action in self.STEP_UP_ACTIONS

    def initiate_hardened_recovery(self, user_id: str, *, delay_hours: int = 24) -> RecoveryRequest:
        req = RecoveryRequest(
            request_id=f"rec_{secrets.token_hex(10)}",
            user_id=user_id,
            unlock_at=datetime.now(UTC) + timedelta(hours=delay_hours),
            notified=True,
        )
        self._recoveries[req.request_id] = req
        return req

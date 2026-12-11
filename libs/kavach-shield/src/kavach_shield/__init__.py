"""KAVACH Shield — Quantum-safe auth, MFA, DPoP sessions, PQ envelope encryption, and adaptive risk."""

from kavach_shield.auth import (
    OpaqueAuthFlow,
    PQEnvelopeEncryptor,
    SignedAuditLog,
    hash_password_argon2id,
    verify_password,
)
from kavach_shield.mfa import MFASuite, generate_totp_code, verify_totp_code
from kavach_shield.risk import (
    AdaptiveRiskEngine,
    AuthRiskContext,
    RiskAssessment,
    check_hibp_k_anonymity,
)
from kavach_shield.tokens import HybridTokenService, IssuedTokenPair

__all__ = [
    "AdaptiveRiskEngine",
    "AuthRiskContext",
    "HybridTokenService",
    "IssuedTokenPair",
    "MFASuite",
    "OpaqueAuthFlow",
    "PQEnvelopeEncryptor",
    "RiskAssessment",
    "SignedAuditLog",
    "check_hibp_k_anonymity",
    "generate_totp_code",
    "hash_password_argon2id",
    "verify_password",
    "verify_totp_code",
]

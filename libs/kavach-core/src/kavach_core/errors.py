"""Typed domain exceptions for KAVACH."""


class KavachError(Exception):
    """Base exception for all KAVACH domain errors."""


class ScopeViolationError(KavachError):
    """Raised when a network or scan action violates ScopeGuard rules."""


class VerificationRequiredError(KavachError):
    """Raised when an active/intrusive scan is attempted on an unverified target."""


class BudgetExceededError(KavachError):
    """Raised when a scan or agent exceeds its step/request/time/token budget."""


class ValidationError(KavachError):
    """Raised when input or schema validation fails."""

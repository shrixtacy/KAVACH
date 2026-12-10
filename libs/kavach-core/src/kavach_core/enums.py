"""Domain enumerations for KAVACH."""

from enum import StrEnum


class TargetType(StrEnum):
    DOMAIN = "domain"
    IP_RANGE = "ip_range"
    URL = "url"
    GIT_REPO = "git_repo"
    API_SPEC = "api_spec"


class VerificationStatus(StrEnum):
    UNVERIFIED = "unverified"
    PENDING = "pending"
    VERIFIED = "verified"
    FAILED = "failed"
    EXPIRED = "expired"


class VerificationMethod(StrEnum):
    DNS_TXT = "dns_txt"
    WELL_KNOWN_FILE = "well_known_file"
    GITHUB_APP = "github_app"
    PASSIVE_ONLY = "passive_only"


class ScanKind(StrEnum):
    CRYPTO = "crypto"
    VULN = "vuln"
    PENTEST = "pentest"
    FULL = "full"


class ScanMode(StrEnum):
    PASSIVE = "passive"
    ACTIVE = "active"
    INTRUSIVE = "intrusive"


class ScanStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class FindingType(StrEnum):
    VULN = "vuln"
    CRYPTO = "crypto"
    MISCONFIG = "misconfig"
    SECRET = "secret"
    DEPENDENCY = "dependency"


class Severity(StrEnum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class FindingStatus(StrEnum):
    OPEN = "open"
    VALIDATED = "validated"
    FALSE_POSITIVE = "false_positive"
    FIXED = "fixed"
    ACCEPTED = "accepted"


class QuantumStatus(StrEnum):
    VULNERABLE = "vulnerable"
    WEAKENED = "weakened"
    BROKEN_CLASSICALLY = "broken_classically"
    SAFE = "safe"
    SAFE_HYBRID = "safe_hybrid"
    UNKNOWN = "unknown"


class CryptoPrimitive(StrEnum):
    PKE = "pke"
    KEM = "kem"
    SIGNATURE = "signature"
    KEY_AGREEMENT = "key-agreement"
    AE = "ae"
    BLOCK_CIPHER = "block-cipher"
    STREAM_CIPHER = "stream-cipher"
    HASH = "hash"
    MAC = "mac"
    KDF = "kdf"
    OTHER = "other"


class AssetType(StrEnum):
    ALGORITHM = "algorithm"
    CERTIFICATE = "certificate"
    PROTOCOL = "protocol"
    RELATED_CRYPTO_MATERIAL = "related-crypto-material"

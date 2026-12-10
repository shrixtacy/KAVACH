"""KAVACH scanner plugin framework and built-in scanners."""

from kavach_scanners.base import RawFinding, ScanContext, Scanner, ScopedNetworkClient
from kavach_scanners.normalizers.normalize import deduplicate_findings, normalize_raw_finding
from kavach_scanners.registry import ScannerRegistry

__all__ = [
    "RawFinding",
    "ScanContext",
    "Scanner",
    "ScannerRegistry",
    "ScopedNetworkClient",
    "deduplicate_findings",
    "normalize_raw_finding",
]

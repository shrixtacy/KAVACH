"""Entry-point based scanner plugin registry."""

from __future__ import annotations

from importlib.metadata import entry_points

from kavach_scanners.base import Scanner


class ScannerRegistry:
    """Discovers built-in and third-party scanners via `kavach.scanners` entry points."""

    def __init__(self) -> None:
        self._scanners: dict[str, type[Scanner]] = {}
        self._load_builtins()

    def _load_builtins(self) -> None:
        from kavach_scanners.deps.scanner import DepsScanner
        from kavach_scanners.repo.scanner import RepoScanner
        from kavach_scanners.secrets.scanner import SecretsScanner
        from kavach_scanners.ssh.scanner import SSHScanner
        from kavach_scanners.tls.scanner import TLSScanner
        from kavach_scanners.web.scanner import WebVulnScanner

        for cls in (
            TLSScanner,
            RepoScanner,
            WebVulnScanner,
            DepsScanner,
            SecretsScanner,
            SSHScanner,
        ):
            self._scanners[cls.name] = cls

    def discover_entrypoints(self) -> None:
        for ep in entry_points(group="kavach.scanners"):
            loaded = ep.load()
            if isinstance(loaded, type) and issubclass(loaded, Scanner):
                self._scanners[loaded.name] = loaded

    def get(self, name: str) -> Scanner:
        if name not in self._scanners:
            raise KeyError(f"Unknown scanner plugin: {name}")
        return self._scanners[name]()

    def list_names(self) -> list[str]:
        return sorted(self._scanners.keys())

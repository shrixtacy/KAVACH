"""Hash-chained append-only audit log for all network and security actions."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any


@dataclass(frozen=True)
class AuditEntry:
    actor: str
    action: str
    target: str
    tool: str
    payload_hash: str
    prev_hash: str
    hash: str
    timestamp: str
    details: dict[str, Any] = field(default_factory=dict)


class AuditLog:
    """In-memory hash-chained append-only audit log (persisted by API/worker)."""

    def __init__(self) -> None:
        self._entries: list[AuditEntry] = []

    @property
    def entries(self) -> tuple[AuditEntry, ...]:
        return tuple(self._entries)

    def append(
        self,
        *,
        actor: str,
        action: str,
        target: str,
        tool: str,
        payload: str = "",
        details: dict[str, Any] | None = None,
    ) -> AuditEntry:
        prev_hash = self._entries[-1].hash if self._entries else "0" * 64
        payload_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        timestamp = datetime.now(UTC).isoformat()
        body = json.dumps(
            {
                "actor": actor,
                "action": action,
                "target": target,
                "tool": tool,
                "payload_hash": payload_hash,
                "prev_hash": prev_hash,
                "timestamp": timestamp,
                "details": details or {},
            },
            sort_keys=True,
        )
        entry_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()
        entry = AuditEntry(
            actor=actor,
            action=action,
            target=target,
            tool=tool,
            payload_hash=payload_hash,
            prev_hash=prev_hash,
            hash=entry_hash,
            timestamp=timestamp,
            details=details or {},
        )
        self._entries.append(entry)
        return entry

    def verify_chain(self) -> bool:
        expected_prev = "0" * 64
        for entry in self._entries:
            if entry.prev_hash != expected_prev:
                return False
            body = json.dumps(
                {
                    "actor": entry.actor,
                    "action": entry.action,
                    "target": entry.target,
                    "tool": entry.tool,
                    "payload_hash": entry.payload_hash,
                    "prev_hash": entry.prev_hash,
                    "timestamp": entry.timestamp,
                    "details": entry.details,
                },
                sort_keys=True,
            )
            if hashlib.sha256(body.encode("utf-8")).hexdigest() != entry.hash:
                return False
            expected_prev = entry.hash
        return True

"""Codemods for migrating Python quantum-vulnerable / broken crypto to kavach-crypto."""

from __future__ import annotations

import re


def apply_python_crypto_codemod(source: str) -> tuple[str, list[str]]:
    """Replace broken hashes & flag RSA keygen with crypto-agility wrapper suggestions."""
    changes: list[str] = []
    updated = source

    if "hashlib.md5(" in updated:
        updated = re.sub(r"hashlib\.md5\(", "hashlib.sha256(", updated)
        changes.append("Replaced hashlib.md5() with hashlib.sha256()")

    if "hashlib.sha1(" in updated:
        updated = re.sub(r"hashlib\.sha1\(", "hashlib.sha256(", updated)
        changes.append("Replaced hashlib.sha1() with hashlib.sha256()")

    if "rsa.generate_private_key(" in updated and "kavach_crypto" not in updated:
        updated = (
            "# TODO(kavach): Migrate RSA keygen to kavach_crypto.Crypto.from_config()\n"
            + updated
        )
        changes.append("Annotated rsa.generate_private_key() for kavach_crypto migration")

    return updated, changes

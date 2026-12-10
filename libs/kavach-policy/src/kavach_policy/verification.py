"""Ownership verification via DNS TXT or .well-known file."""

from __future__ import annotations

import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID

import dns.resolver
import httpx

from kavach_core.enums import VerificationMethod, VerificationStatus
from kavach_core.models import VerificationChallenge


class OwnershipVerifier:
    """Generates and verifies domain/URL ownership challenges."""

    TXT_PREFIX = "kavach-verify="
    WELL_KNOWN_PATH = "/.well-known/kavach-verification.txt"

    def create_challenge(
        self,
        *,
        target_id: UUID,
        target_value: str,
        method: VerificationMethod,
        ttl_hours: int = 24,
    ) -> VerificationChallenge:
        token = secrets.token_urlsafe(24)
        domain = target_value.replace("https://", "").replace("http://", "").split("/")[0]
        if method == VerificationMethod.DNS_TXT:
            expected = f"_kavach.{domain} TXT \"{self.TXT_PREFIX}{token}\""
        elif method == VerificationMethod.WELL_KNOWN_FILE:
            expected = f"https://{domain}{self.WELL_KNOWN_PATH} -> {self.TXT_PREFIX}{token}"
        else:
            expected = f"{self.TXT_PREFIX}{token}"

        return VerificationChallenge(
            target_id=target_id,
            method=method,
            token=token,
            expected_record=expected,
            status=VerificationStatus.PENDING,
            expires_at=datetime.now(UTC) + timedelta(hours=ttl_hours),
        )

    def verify_dns_txt(self, domain: str, expected_token: str) -> bool:
        record_name = f"_kavach.{domain.strip().rstrip('.')}"
        expected_value = f"{self.TXT_PREFIX}{expected_token}"
        try:
            answers = dns.resolver.resolve(record_name, "TXT", lifetime=5.0)
            for rdata in answers:
                txt = "".join(s.decode("utf-8", errors="ignore") for s in rdata.strings)
                if txt.strip() == expected_value:
                    return True
        except Exception:
            return False
        return False

    async def verify_well_known_file(self, domain_or_url: str, expected_token: str) -> bool:
        base = domain_or_url.rstrip("/")
        if not base.startswith(("http://", "https://")):
            base = f"https://{base}"
        url = f"{base}{self.WELL_KNOWN_PATH}"
        expected_value = f"{self.TXT_PREFIX}{expected_token}"
        try:
            async with httpx.AsyncClient(timeout=5.0, follow_redirects=False) as client:
                resp = await client.get(url)
                return resp.status_code == 200 and expected_value in resp.text
        except Exception:
            return False

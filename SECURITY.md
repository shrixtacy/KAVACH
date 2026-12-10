# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues.**

If you discover a security vulnerability in KAVACH (including `ScopeGuard` bypasses, SSRF, prompt injection in agents, parser crashes, or credential leaks):

1. Use GitHub's **Private Vulnerability Reporting** on this repository, or email `security@kavach.local` (replace with your security contact before public launch).
2. Include steps to reproduce, affected component(s), and potential impact.
3. We acknowledge reports within 48 hours and aim to release a fix within 90 days under coordinated disclosure.

## Security Guarantees

- KAVACH never ships custom cryptographic primitives.
- All network-touching workers pass through `ScopeGuard` (blocks private/link-local/loopback/metadata IPs by default, re-resolves DNS at connect time, enforces append-only hash-chained audit logs).
- LLMs never receive raw secrets (redacted via `kavach-agents` redaction layer) and never execute shell commands.

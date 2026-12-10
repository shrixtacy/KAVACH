# KAVACH Threat Model (STRIDE)

- **Spoofing**: Prevented via DNS TXT / `.well-known` ownership verification and signed job tokens.
- **Tampering**: Hash-chained append-only `audit_log` and CycloneDX CBOM integrity.
- **Repudiation**: Every `ScopeGuard` network connection is logged with actor, target, tool, and payload hash.
- **Information Disclosure**: `redact_secrets()` strips tokens/keys before any LLM call.
- **Denial of Service**: `ScanBudget` enforces max steps, max requests, max tokens, and wall-clock limits outside the LLM.
- **Elevation of Privilege**: `ScopeGuard` blocks RFC1918/link-local/metadata IPs (`169.254.0.0/16`) and re-resolves DNS at connect time.

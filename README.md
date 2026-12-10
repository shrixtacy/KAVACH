# KAVACH — Open-Source Quantum-Readiness & Agentic Pentest Platform

> **Scan any domain, repo, or app → get a Quantum Readiness Score, a CycloneDX 1.6 CBOM (Cryptographic Bill of Materials), and agent-validated vulnerabilities → auto-fix via PRs or a drop-in hybrid-PQC gateway.**

> ⚠️ **Responsible Use Notice**: Only scan targets you own or have explicit written permission to test. KAVACH enforces ownership verification (DNS TXT / `.well-known` file / GitHub App) for all active scans via `ScopeGuard`.

## Product Pillars

1. **Discover** — Finds all crypto usage: TLS endpoints (including `X25519MLKEM768` hybrid PQ probes), certificates, SSH, code (Semgrep), and dependencies (Syft/Trivy) → CycloneDX 1.6 CBOM.
2. **Assess** — Deterministic Quantum Readiness Score (0–100) modeling Harvest-Now-Decrypt-Later (HNDL) risk + CVSS v4 / EPSS vulnerability risk.
3. **Validate** — LangGraph-based agentic pentest (`Recon → Planner → Executor → Validator → Chainer → Reporter`) with strict `ScopeGuard` allowlists and zero-trust sandboxing.
4. **Remediate** — Codemods, PQ-ready TLS config generators (nginx, Caddy, Envoy, HAProxy, Apache), PR bot, crypto-agility SDKs (Python, TypeScript, Go), and a Rust hybrid-PQC reverse proxy (`pq-gateway`).
5. **Report** — HTML, PDF, Markdown, SARIF 2.1.0, CycloneDX 1.6 CBOM JSON, and CSV with compliance mappings (NIST IR 8547, CERT-In, RBI, DPDP, OWASP ASVS).

## Quick Start

### Local CLI (`kavach`)
```bash
# Install in a Python 3.12+ virtual environment
pip install -e libs/kavach-core -e libs/kavach-policy -e libs/kavach-cbom \
  -e libs/kavach-scoring -e libs/kavach-scanners -e libs/kavach-remediation \
  -e libs/kavach-reporting -e apps/cli

# Scan a domain (passive TLS + PQ probe)
kavach scan example.com --mode passive

# Scan a local repository
kavach scan ./path/to/repo --kind repo

# Generate PQ-ready nginx config
kavach gateway config --server nginx --domain example.com
```

### Full Stack (Docker Compose)
```bash
cp deploy/compose/.env.example deploy/compose/.env
docker compose -f deploy/compose/docker-compose.yml up --build
```
- API: `http://localhost:8000/docs`
- Web Dashboard: `http://localhost:3000`
- MinIO Console: `http://localhost:9001`

## Architecture

See [KAVACH_BLUEPRINT.md](KAVACH_BLUEPRINT.md) and `docs/architecture/` for full details.

# KAVACH — Open-Source Quantum-Readiness & Agentic Pentest Platform

> Working name: **Kavach** (Hindi: armor). Rename anytime; grep-replace `kavach`.
> Status: Blueprint v1.0 · License target: Apache-2.0 · Goal: ship a usable OSS v0.1 in 8 weeks, v1.0 in ~6 months.

---

## 0. One-line pitch

**Scan any domain, repo, or app → get a Quantum Readiness Score, a CBOM (Cryptographic Bill of Materials), and agent-validated vulnerabilities → auto-fix via PRs or a drop-in hybrid-PQC gateway.**

### What we are NOT claiming
- We do **not** claim "quantum-proof everything". PQC fixes the *cryptographic layer* only.
- We do **not** invent crypto. We only use NIST-standardized algorithms via audited libraries.
- We do **not** scan targets the user cannot prove they own.

### Non-goals (v1)
- No custom cryptographic primitives.
- No destructive exploitation (no DoS, no data exfil, no persistence).
- No internal-network agents/EDR (maybe v2).
- No mobile app scanning (maybe v2).

---

## 1. Product pillars

| # | Pillar | What it does |
|---|--------|--------------|
| 1 | **Discover** | Finds all crypto usage: TLS endpoints, certs, JWT/SSH configs, code, dependencies → CBOM |
| 2 | **Assess** | Scores quantum risk ("harvest now, decrypt later") + classic vuln scanning |
| 3 | **Validate** | Agentic pentest: safely proves exploitability, kills false positives, builds attack chains |
| 4 | **Remediate** | Auto-PRs for crypto swaps, config generators, hybrid-PQC gateway sidecar |
| 5 | **Report** | Compliance-mapped reports (NIST IR 8547, CERT-In, RBI, DPDP, OWASP ASVS) |

---

## 2. Standards we build on (do not deviate)

- **ML-KEM** (FIPS 203) — key encapsulation (replaces ECDH/RSA key exchange)
- **ML-DSA** (FIPS 204) — signatures (replaces RSA/ECDSA)
- **SLH-DSA** (FIPS 205) — stateless hash-based signatures (conservative fallback)
- **FN-DSA / Falcon** (FIPS 206, draft at time of writing) — track only
- **HQC** — NIST backup KEM selection; track only
- **Hybrid TLS group**: `X25519MLKEM768` (default for in-the-wild PQ TLS)
- **NIST IR 8547** — transition timeline (quantum-vulnerable algs deprecated ~2030, disallowed ~2035; verify latest before publishing)
- **CycloneDX 1.6** — CBOM format (cryptographic asset inventory)
- **OWASP ASVS / Top 10 / API Top 10** — vuln mapping
- **CVSS v4 + EPSS** — severity & exploit likelihood
- **SARIF 2.1.0** — code-scan output interchange

> Always re-verify standard status/dates against nist.gov before each release.

---

## 3. Tech stack (decided)

Principle: **few languages, boring infra, self-host first** (`docker compose up` must work on a laptop).

| Layer | Choice | Why |
|-------|--------|-----|
| Control plane API | **Python 3.12 + FastAPI + Pydantic v2** | Fast to build, best AI/security tooling ecosystem |
| Agents | **LangGraph** + **LiteLLM** | Stateful graphs; provider-agnostic (OpenAI/Anthropic/Ollama local) — important for OSS users |
| Task queue | **Arq (Redis)** → upgrade path to **Temporal** | Simple now, durable workflows later |
| DB | **PostgreSQL 16** + **SQLAlchemy 2 + Alembic** | Relational core; JSONB for raw findings |
| Cache/queue | **Redis 7** | Jobs, rate limits, locks |
| Object storage | **S3 API** (MinIO locally) | Reports, raw scan artifacts, SBOM/CBOM files |
| Search (optional v2) | OpenSearch / pgvector | Finding similarity, RAG over remediation docs |
| Web dashboard | **Next.js 15 (App Router) + TypeScript + Tailwind + shadcn/ui + TanStack Query** | Standard, hireable, great DX |
| CLI | **Python (Typer)** | `kavach scan example.com` — the OSS growth engine |
| PQ Gateway | **Rust** (`tokio`, `hyper`, `rustls` + `aws-lc-rs` for ML-KEM hybrid) | Memory-safe, fast, perfect for a sidecar/proxy |
| Quick PQ path (phase 2a) | Config generators for **nginx / Caddy / Envoy / HAProxy** w/ OpenSSL 3.5+ | Ships PQ TLS to users *before* the Rust gateway is done |
| Crypto-agility SDKs | Python, TypeScript, Go (thin wrappers) | Algorithm chosen by config, not code |
| PQC libs | **liboqs** (+ `liboqs-python`), **OpenSSL 3.5+**, Go `crypto/mlkem`, `aws-lc-rs` | Never hand-roll |
| Scanners (wrapped) | **Nuclei, OWASP ZAP, Semgrep, Trivy, Nmap, sslyze/testssl.sh, gitleaks, Syft** | Don't rebuild what exists; orchestrate + validate |
| Sandbox for scan workers | **Docker + gVisor** (v1), **Firecracker** (v2) | Untrusted target output = hostile input |
| Auth | **Authlib / OIDC** (Keycloak optional), API keys, RBAC | Self-host friendly |
| Observability | **OpenTelemetry → Prometheus + Grafana + Loki** | Industry standard |
| Secrets | **SOPS + age** (dev), **Vault / cloud KMS** (prod) | |
| Packaging | **uv** (Python), **pnpm** (JS), **cargo** (Rust), **Turborepo** (JS orchestration), **just** (task runner) | One command per task |
| Deploy | **Docker Compose** (self-host), **Helm** (k8s), **Terraform** (reference infra) | |
| CI | **GitHub Actions** | |
| Docs | **MkDocs Material** (or Docusaurus) | |

---

## 4. High-level architecture

```
                         ┌──────────────────────────────┐
                         │   Web Dashboard (Next.js)    │
                         └──────────────┬───────────────┘
                                        │ REST/WS
┌───────────┐   REST    ┌───────────────▼───────────────┐      ┌────────────┐
│   CLI     ├──────────►│        API (FastAPI)          │◄────►│ PostgreSQL │
└───────────┘           │ authN/Z · targets · scans ·   │      └────────────┘
┌───────────┐  webhook  │ findings · reports · policy   │      ┌────────────┐
│ GitHub App├──────────►│                               │◄────►│   Redis    │
└───────────┘           └───────────────┬───────────────┘      └────────────┘
                                        │ enqueue                ┌────────────┐
                         ┌──────────────▼───────────────┐ ◄────► │ S3 / MinIO │
                         │      Orchestrator (Arq)      │        └────────────┘
                         └───┬──────────┬───────────┬───┘
            ┌────────────────▼──┐  ┌────▼───────┐  ┌▼──────────────────┐
            │ Crypto Discovery  │  │ Vuln Scan  │  │  Pentest Agent    │
            │ workers (sandbox) │  │ workers    │  │  (LangGraph, sand-│
            │ TLS·Repo·Deps·SSH │  │ ZAP·Nuclei │  │  boxed, scoped)   │
            └─────────┬─────────┘  │ Semgrep... │  └─────────┬─────────┘
                      │            └─────┬──────┘            │
                      └──────────┬───────┴───────────────────┘
                                 ▼
                    ┌─────────────────────────┐
                    │  Normalizer → Findings  │  (unified schema, dedupe, CVSS/EPSS)
                    │  Risk Graph + Scoring   │
                    └────────────┬────────────┘
                                 ▼
              Reports (PDF/HTML/SARIF/CBOM JSON) · Auto-PR · Gateway configs

        ┌─────────────────────────────────────────────┐
        │  PQ Gateway (Rust) — deployed in USER infra │  ← sits in front of legacy apps
        └─────────────────────────────────────────────┘
```

### Key architectural rules
1. **Scanners are plugins** behind one interface (`Scanner.run(target, scope) -> list[RawFinding]`).
2. **Everything normalizes** to a single `Finding` + `CryptoAsset` schema.
3. **Workers have zero trust**: no DB credentials; they talk to the orchestrator via signed job tokens and return results.
4. **Scope enforcement is centralized** — a single `ScopeGuard` that every network-touching component must pass through.
5. **LLM never gets raw secrets** and never executes anything directly; it proposes actions, a deterministic executor validates them against policy.

---

## 5. Monorepo directory structure (industry grade)

```
kavach/
├── .github/
│   ├── workflows/
│   │   ├── ci-python.yml
│   │   ├── ci-web.yml
│   │   ├── ci-rust.yml
│   │   ├── security.yml            # CodeQL, Trivy, gitleaks, cargo-audit, pip-audit
│   │   ├── release.yml             # semantic release, SBOM, cosign signing
│   │   ├── docker-publish.yml
│   │   └── docs.yml
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.yml
│   │   ├── feature_request.yml
│   │   └── new_scanner_plugin.yml
│   ├── PULL_REQUEST_TEMPLATE.md
│   ├── CODEOWNERS
│   ├── dependabot.yml
│   └── labeler.yml
│
├── apps/
│   ├── api/                        # FastAPI control plane
│   │   ├── src/kavach_api/
│   │   │   ├── main.py
│   │   │   ├── config.py           # pydantic-settings
│   │   │   ├── deps.py             # DI: db session, current user, scope guard
│   │   │   ├── routers/
│   │   │   │   ├── auth.py
│   │   │   │   ├── targets.py
│   │   │   │   ├── verification.py # DNS TXT / file ownership proof
│   │   │   │   ├── scans.py
│   │   │   │   ├── findings.py
│   │   │   │   ├── cbom.py
│   │   │   │   ├── reports.py
│   │   │   │   ├── policies.py
│   │   │   │   ├── integrations.py # GitHub/GitLab/Slack/Jira
│   │   │   │   └── health.py
│   │   │   ├── services/           # business logic (no HTTP here)
│   │   │   ├── repositories/       # DB access layer
│   │   │   ├── models/             # SQLAlchemy models
│   │   │   ├── schemas/            # Pydantic request/response
│   │   │   ├── security/           # authn, authz, rate-limit, audit log
│   │   │   ├── events/             # outbox + websocket broadcaster
│   │   │   └── observability/
│   │   ├── migrations/             # Alembic
│   │   ├── tests/{unit,integration}/
│   │   ├── pyproject.toml
│   │   └── Dockerfile
│   │
│   ├── worker/                     # Arq workers (orchestrator + runners)
│   │   ├── src/kavach_worker/
│   │   │   ├── main.py
│   │   │   ├── jobs/               # scan_domain.py, scan_repo.py, run_pentest.py ...
│   │   │   ├── sandbox/            # docker/gVisor runner, resource limits
│   │   │   └── scope_guard.py      # (imports from libs/policy)
│   │   ├── tests/
│   │   ├── pyproject.toml
│   │   └── Dockerfile
│   │
│   ├── web/                        # Next.js dashboard
│   │   ├── src/
│   │   │   ├── app/
│   │   │   │   ├── (auth)/login/
│   │   │   │   ├── (dashboard)/
│   │   │   │   │   ├── overview/
│   │   │   │   │   ├── targets/
│   │   │   │   │   ├── scans/[id]/
│   │   │   │   │   ├── findings/
│   │   │   │   │   ├── cbom/
│   │   │   │   │   ├── migration-plan/
│   │   │   │   │   ├── reports/
│   │   │   │   │   └── settings/
│   │   │   │   └── api/            # BFF routes only if needed
│   │   │   ├── components/{ui,charts,findings,cbom,graph}/
│   │   │   ├── lib/{api-client,auth,utils}/
│   │   │   ├── hooks/
│   │   │   └── styles/
│   │   ├── tests/{unit,e2e}/       # vitest + playwright
│   │   ├── package.json
│   │   └── Dockerfile
│   │
│   └── cli/                        # `kavach` command
│       ├── src/kavach_cli/
│       │   ├── main.py             # Typer app
│       │   ├── commands/{scan,cbom,report,verify,gateway,init}.py
│       │   ├── output/             # table/json/sarif/markdown renderers
│       │   └── local_mode.py       # run scanners w/o server
│       ├── tests/
│       └── pyproject.toml
│
├── services/
│   └── pq-gateway/                 # Rust hybrid-PQC reverse proxy / sidecar
│       ├── Cargo.toml
│       ├── src/
│       │   ├── main.rs
│       │   ├── config.rs           # YAML config, hot reload
│       │   ├── tls/{mod,hybrid,certs,policy}.rs
│       │   ├── proxy/{mod,upstream,headers}.rs
│       │   ├── metrics.rs          # Prometheus
│       │   └── telemetry.rs        # reports negotiated groups back to Kavach
│       ├── tests/
│       ├── benches/
│       └── Dockerfile
│
├── libs/                           # shared Python libraries (uv workspace members)
│   ├── kavach-core/                # domain models, enums, errors, constants
│   │   └── src/kavach_core/{models,enums,errors,schema_version}.py
│   ├── kavach-policy/              # ScopeGuard, ownership verification, rate policy
│   ├── kavach-cbom/                # CycloneDX 1.6 CBOM builder + validator
│   ├── kavach-scoring/             # quantum risk + vuln risk scoring engine
│   ├── kavach-scanners/            # plugin framework + built-in scanners
│   │   └── src/kavach_scanners/
│   │       ├── base.py             # Scanner ABC, RawFinding, ScanContext
│   │       ├── registry.py         # entry-point based plugin loading
│   │       ├── tls/                # cert chain, ciphers, PQ group probe
│   │       ├── repo/               # semgrep crypto rules runner, dep analysis
│   │       ├── web/                # zap + nuclei wrappers
│   │       ├── deps/               # syft/trivy wrappers
│   │       ├── secrets/            # gitleaks wrapper
│   │       ├── ssh/                # host key / kex algorithm audit
│   │       └── normalizers/        # tool-specific → Finding
│   ├── kavach-agents/              # LangGraph agents
│   │   └── src/kavach_agents/
│   │       ├── pentest/{graph,nodes,state,prompts}.py
│   │       ├── triage/             # false-positive killer
│   │       ├── remediation/        # fix PR generator
│   │       ├── tools/              # typed, policy-gated tools the agent may call
│   │       ├── llm/                # LiteLLM router, redaction, eval hooks
│   │       └── evals/              # agent eval datasets + harness
│   ├── kavach-remediation/         # codemods, config generators, PR bot
│   │   └── src/kavach_remediation/
│   │       ├── codemods/{python,js,java,go}/
│   │       ├── configgen/{nginx,caddy,envoy,haproxy,apache}/
│   │       └── vcs/{github,gitlab}.py
│   └── kavach-reporting/           # PDF/HTML/SARIF/Markdown report builders + templates
│
├── sdks/                           # crypto-agility SDKs (published separately)
│   ├── python/                     # kavach-crypto
│   ├── typescript/                 # @kavach/crypto
│   └── go/                         # github.com/<org>/kavach-go
│
├── rules/                          # community-contributed detection content
│   ├── semgrep/{python,javascript,java,go,csharp,php}/crypto-*.yml
│   ├── nuclei/                     # custom templates (misconfig, PQ TLS checks)
│   ├── cbom-mappings/              # algorithm → quantum-safety classification YAML
│   └── compliance/                 # control mappings: nist, certin, rbi, dpdp, asvs
│
├── deploy/
│   ├── compose/
│   │   ├── docker-compose.yml          # full stack, dev
│   │   ├── docker-compose.prod.yml
│   │   └── .env.example
│   ├── helm/kavach/                    # Chart.yaml, values.yaml, templates/
│   ├── terraform/{aws,gcp,modules}/
│   ├── grafana/dashboards/
│   └── sandbox/{seccomp.json,gvisor-config.toml}
│
├── labs/                           # intentionally vulnerable targets for tests & demos
│   ├── juice-shop/                 # OWASP Juice Shop compose
│   ├── legacy-rsa-app/             # RSA-2048 only TLS + JWT RS256 demo
│   └── pq-enabled-app/             # app behind pq-gateway, expected 100% score
│
├── tests/
│   ├── e2e/                        # full-stack tests against labs/
│   ├── contract/                   # OpenAPI schema tests
│   └── load/                       # k6 scripts
│
├── docs/
│   ├── index.md
│   ├── getting-started/{install,quickstart,self-hosting}.md
│   ├── concepts/{quantum-risk,cbom,scoring,hybrid-pqc,scope-and-consent}.md
│   ├── guides/{migrate-to-pqc,write-a-scanner-plugin,write-a-rule,ci-integration}.md
│   ├── reference/{api,cli,config,schema}.md
│   ├── architecture/{overview,threat-model,adr/}.md
│   └── mkdocs.yml
│
├── scripts/                        # dev scripts (bootstrap, seed, gen-openapi, release)
├── tools/                          # codegen: openapi → ts client, schema export
│
├── .editorconfig
├── .gitignore
├── .gitattributes
├── .pre-commit-config.yaml         # ruff, mypy, eslint, prettier, gitleaks, cargo fmt/clippy
├── justfile                        # `just dev`, `just test`, `just lint`, `just release`
├── pyproject.toml                  # uv workspace root
├── pnpm-workspace.yaml
├── turbo.json
├── Cargo.toml                      # cargo workspace root
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── GOVERNANCE.md
├── LICENSE                         # Apache-2.0
├── NOTICE
├── README.md
├── ROADMAP.md
├── SECURITY.md                     # vuln disclosure policy (a security tool needs this on day 1)
└── SUPPORT.md
```

### Dependency direction (enforce with import-linter)
```
apps/*  →  libs/kavach-agents, kavach-scanners, kavach-remediation, kavach-reporting
libs/*  →  kavach-scoring, kavach-cbom, kavach-policy  →  kavach-core
kavach-core depends on NOTHING internal.
```
No cycles. `apps/api` never imports `apps/worker` and vice-versa.

---

## 6. Core modules in detail

### 6.1 Target & ownership verification (build FIRST — legal safety)

Target types: `domain`, `ip_range`, `url`, `git_repo`, `api_spec (OpenAPI)`.

Verification methods (at least one required before any active scan):
1. **DNS TXT**: `kavach-verify=<random_token>` on `_kavach.<domain>`
2. **File**: `https://<domain>/.well-known/kavach-verification.txt` containing token
3. **Git repo**: GitHub App installation on the repo (proves access)
4. **Passive-only mode** (no verification): allowed *only* for non-intrusive checks (public cert chain, PQ handshake probe, public DNS) — these are what any browser does.

`ScopeGuard` rules (single choke point):
- Reject private/link-local/loopback/metadata IPs (`10/8, 172.16/12, 192.168/16, 169.254/16, 127/8, ::1, fc00::/7`) **unless** explicitly self-hosted allowlisted — prevents SSRF against the platform itself.
- Re-resolve DNS at connect time (anti DNS-rebinding).
- Enforce scope: only verified hosts/paths, max rate, max duration, allowed techniques.
- Write every network action to an **append-only audit log** (who, what, when, target, tool, hash of payload).
- Global **kill switch** per scan and per tenant.

### 6.2 Crypto Discovery → CBOM

**Sources**
| Source | Method | Output |
|--------|--------|--------|
| Live TLS | handshake probes; cert chain parse; cipher/group enumeration; **PQ probe** (offer only `X25519MLKEM768`, see if server negotiates) | certs, protocols, kex groups |
| Code | Semgrep rules in `rules/semgrep` for RSA/ECC/DSA/MD5/SHA-1/DES/RC4/ECB, `jwt` alg `RS256/ES256`, hard-coded key sizes | algorithm usages w/ file:line |
| Dependencies | Syft/Trivy SBOM → map libs (openssl version, bouncycastle, cryptography, jsonwebtoken…) to crypto capabilities | library assets |
| SSH | kex/host-key algorithms via `ssh-audit` style probe | algorithms |
| Config files | nginx/apache/haproxy/k8s ingress/`openssl.cnf`/JWT configs | configured suites |
| Certificates | CT logs (passive) for subdomain + cert inventory | cert assets |

**PQ probe (MVP implementation)**: run OpenSSL ≥ 3.5 CLI in the worker container:
```bash
openssl s_client -connect example.com:443 -groups X25519MLKEM768 -brief </dev/null
```
Parse negotiated group. Fall back to classical group probe to enumerate what *is* supported. (Later: native Rust/Go probe for speed.)

**CBOM output**: CycloneDX 1.6 with `cryptographic-asset` components. Sample fragment:
```json
{
  "bomFormat": "CycloneDX",
  "specVersion": "1.6",
  "components": [
    {
      "type": "cryptographic-asset",
      "name": "RSA-2048",
      "bom-ref": "crypto/algorithm/rsa-2048@api.example.com:443",
      "cryptoProperties": {
        "assetType": "algorithm",
        "algorithmProperties": {
          "primitive": "pke",
          "parameterSetIdentifier": "2048",
          "nistQuantumSecurityLevel": 0
        }
      },
      "properties": [
        {"name": "kavach:quantum_vulnerable", "value": "true"},
        {"name": "kavach:location", "value": "tls://api.example.com:443"}
      ]
    }
  ]
}
```

**Classification table** (`rules/cbom-mappings/algorithms.yml`):
```yaml
- id: rsa
  family: asymmetric
  quantum_status: vulnerable          # Shor
  replacement: [ml-kem, ml-dsa]
- id: ecdsa
  quantum_status: vulnerable
  replacement: [ml-dsa, slh-dsa]
- id: ecdh
  quantum_status: vulnerable
  replacement: [ml-kem, hybrid-x25519-mlkem768]
- id: aes-128
  quantum_status: weakened            # Grover; prefer 256
  replacement: [aes-256]
- id: aes-256
  quantum_status: safe
- id: sha-1
  quantum_status: broken_classically
  replacement: [sha-256, sha3-256]
- id: ml-kem-768
  quantum_status: safe
- id: x25519mlkem768
  quantum_status: safe_hybrid
```

### 6.3 Scoring engine (`libs/kavach-scoring`)

**Quantum Readiness Score (0–100)** — transparent, documented, deterministic. Starting formula (tune with real data):

```
For each crypto asset i:
  vuln_i      = 1 if quantum_vulnerable else (0.3 if weakened else 0)
  exposure_i  = internet_facing ? 1.0 : 0.5
  lifetime_i  = data_secrecy_years (user-tag; default 5)  # HNDL relevance
  hndl_i      = min(1, lifetime_i / 10)  if asset is key-exchange/encryption else 0
  sig_i       = 0.6  if asset is signature (forgery risk, not HNDL)
  weight_i    = vuln_i * exposure_i * max(hndl_i, sig_i)

QuantumRisk = 100 * (1 - exp(-k * Σ weight_i))     # k ≈ 0.15, saturating
ReadinessScore = 100 - QuantumRisk
```
Report **both** score and top contributing assets ("why this score") — explainability is a feature.

**Vulnerability Risk**: `CVSS v4 base × EPSS × exposure × (validated_exploit ? 1.5 : 1.0) × asset_criticality`.

**Unified Risk Graph**: nodes = assets/findings, edges = "enables", "exposes", "depends_on". Used for attack chains + prioritization.

### 6.4 Vulnerability scanning

Wrappers (each in its own sandbox container, pinned image digests):
- **Nuclei** (templates + our `rules/nuclei`)
- **ZAP** (baseline → active, only if verified ownership)
- **Semgrep** (SAST) / **Trivy** (deps + IaC) / **gitleaks** (secrets)
- **Nmap** (service detection, safe scripts only)

Every wrapper returns `RawFinding`; `normalizers/` maps to `Finding`:

```python
class Finding(BaseModel):
    id: UUID
    scan_id: UUID
    target_id: UUID
    type: Literal["vuln", "crypto", "misconfig", "secret", "dependency"]
    title: str
    description: str
    severity: Literal["info", "low", "medium", "high", "critical"]
    cvss_v4: float | None
    epss: float | None
    cwe: list[str]
    owasp: list[str]
    location: Location            # url/file:line/host:port
    evidence: list[Evidence]      # request/response, snippet (redacted)
    source_tool: str
    status: Literal["open", "validated", "false_positive", "fixed", "accepted"]
    validated: bool               # agent-confirmed exploitable
    fingerprint: str              # stable hash for dedupe across scans
    remediation: Remediation | None
    quantum_relevance: bool
```

### 6.5 Agentic pentest (the differentiator)

LangGraph state machine:

```
 ┌─────────┐   ┌──────────┐   ┌───────────┐   ┌────────────┐   ┌───────────┐
 │  Recon  ├──►│ Planner  ├──►│ Executor  ├──►│ Validator  ├──►│ Chainer   │
 └─────────┘   └────▲─────┘   └─────┬─────┘   └─────┬──────┘   └─────┬─────┘
                    │               │ policy-denied │ false-positive │
                    └───────────────┴───────────────┘                ▼
                                                              ┌───────────┐
                                                              │ Reporter  │
                                                              └───────────┘
```

| Node | Responsibility |
|------|----------------|
| Recon | Aggregate scanner output, crawl, map attack surface, tech fingerprint |
| Planner | LLM proposes ranked hypotheses ("IDOR on /api/orders/{id}?") |
| Executor | **Deterministic** tool runner: only calls from the typed tool registry; every call passes `ScopeGuard` + technique allowlist |
| Validator | Re-tests safely to produce PoC; compares responses; marks `validated=true` or discards as FP |
| Chainer | Builds multi-step attack paths over the risk graph |
| Reporter | Writes finding narrative + fix suggestion + minimal PoC (redacted) |

**Hard safety rules for agents**
1. Tools are an **allowlist** (`http_request`, `fuzz_param`, `check_auth_bypass`, `tls_probe`...). No shell, no arbitrary code.
2. **Non-destructive by default**: GET/HEAD/OPTIONS + safe POST to sandbox endpoints only; "intrusive mode" requires explicit opt-in per scan.
3. Budgets: max steps, max requests, max tokens, max wall-clock — enforced outside the LLM.
4. **Prompt-injection defense**: all target-originated content is wrapped as untrusted data; model output is schema-validated; no tool args are accepted unless they pass policy.
5. **Redaction layer** before anything goes to an LLM (secrets, tokens, PII patterns).
6. Human-in-the-loop checkpoint for any action above a risk threshold.
7. Full trace stored (LangSmith-compatible/OpenTelemetry) for replay and audit.

Eval harness (`libs/kavach-agents/evals`): run agent against `labs/juice-shop` and score **recall of known vulns, false-positive rate, safety violations (must be 0)**. Gate releases on it.

### 6.6 Remediation

1. **Codemods** (`libs/kavach-remediation/codemods`): e.g., Python `rsa.generate_private_key` → crypto-agile wrapper; JWT `RS256` → configurable alg with ML-DSA-ready interface; MD5/SHA-1 → SHA-256.
2. **Config generators** (Phase 2a — fastest path to real PQ TLS):
```nginx
# nginx built against OpenSSL >= 3.5
ssl_protocols TLSv1.3;
ssl_ecdh_curve X25519MLKEM768:X25519:secp256r1;
```
3. **PR bot**: GitHub App opens PRs with diff, explanation, test suggestions, risk notes.
4. **PQ Gateway** (Rust): sits in front of legacy upstreams, terminates hybrid-PQ TLS, forwards classical (or mTLS) internally, reports negotiated groups to Kavach.

Gateway config sketch (`pq-gateway.yaml`):
```yaml
listen: 0.0.0.0:443
tls:
  min_version: "1.3"
  groups: [X25519MLKEM768, X25519, secp256r1]   # PQ first, classical fallback
  certs:
    - domain: app.example.com
      cert: /etc/kavach/certs/app.crt
      key:  /etc/kavach/certs/app.key
upstreams:
  - name: legacy-app
    address: http://10.0.0.12:8080
    match: { host: app.example.com }
telemetry:
  kavach_api: https://kavach.internal/api/v1
  token_file: /etc/kavach/token
  report_interval: 60s
metrics: { listen: 127.0.0.1:9100 }
```

### 6.7 Crypto-agility SDK

Goal: apps call intent, not algorithms.

```python
from kavach_crypto import Crypto

crypto = Crypto.from_config("kavach-crypto.yaml")
ct = crypto.kem.encapsulate(peer_public_key)      # alg picked by policy
sig = crypto.sign.sign(message, key)              # ML-DSA / hybrid per policy
```
```yaml
# kavach-crypto.yaml
policy: hybrid-preferred      # classical | hybrid-preferred | pq-only
kem: { primary: ml-kem-768, hybrid_with: x25519 }
signature: { primary: ml-dsa-65, hybrid_with: ecdsa-p256 }
```
Rules: algorithm IDs are strings from config; ciphertext/signature envelopes carry an algorithm identifier + version so old data stays decryptable after rotation. Backend: liboqs / OpenSSL provider. No custom primitives.

### 6.8 Reporting
- Formats: **HTML, PDF (WeasyPrint), Markdown, SARIF, CBOM JSON, CSV**
- Sections: Executive summary · Quantum Readiness Score + "why" · CBOM table · Findings by severity · Validated attack chains · Migration plan (phased: *quick wins → hybrid TLS → signatures → long-term*) · Compliance mapping
- Compliance mapping files in `rules/compliance/*.yml`: each control → finding types/CBOM predicates.

---

## 7. Data model (PostgreSQL)

```
tenants(id, name, created_at)
users(id, tenant_id, email, role, ...)
api_keys(id, tenant_id, hashed_key, scopes, last_used_at)
targets(id, tenant_id, type, value, verification_status, verification_method, verified_at, tags jsonb)
verifications(id, target_id, method, token, status, expires_at)
scans(id, tenant_id, target_id, kind, mode, status, config jsonb, started_at, finished_at, budget jsonb)
scan_artifacts(id, scan_id, kind, s3_key, sha256)
crypto_assets(id, tenant_id, target_id, scan_id, asset_type, algorithm, parameter_set, quantum_status, location, metadata jsonb, first_seen, last_seen)
findings(id, tenant_id, target_id, scan_id, type, severity, cvss_v4, epss, status, validated, fingerprint, data jsonb)
finding_events(id, finding_id, actor, event, payload jsonb, at)          -- status history
attack_chains(id, scan_id, steps jsonb, impact, score)
remediations(id, finding_id, kind, pr_url, status)
reports(id, scan_id, format, s3_key, generated_at)
policies(id, tenant_id, name, rules jsonb)
audit_log(id, tenant_id, actor, action, target, details jsonb, prev_hash, hash, at)   -- hash-chained, append-only
```
Index: `findings(fingerprint)`, `crypto_assets(target_id, algorithm)`, `scans(tenant_id, status)`. Row-level security by `tenant_id` from day 1 (even if single-tenant OSS).

---

## 8. API design (REST, versioned `/api/v1`)

```
POST   /auth/token
GET    /targets                      POST /targets
POST   /targets/{id}/verify          GET  /targets/{id}/verification
POST   /scans                        # {target_id, kind: crypto|vuln|pentest|full, mode: passive|active|intrusive}
GET    /scans/{id}                   GET  /scans/{id}/events   (SSE/WebSocket)
POST   /scans/{id}/cancel
GET    /findings?severity=&status=&validated=
PATCH  /findings/{id}                # status transitions, notes
GET    /cbom/{target_id}             # CycloneDX JSON
GET    /score/{target_id}            # readiness score + contributors
POST   /remediations                 # generate PR / config
GET    /reports/{scan_id}?format=pdf
POST   /integrations/github/webhook
GET    /health   GET /ready   GET /metrics
```
Conventions: OpenAPI auto-generated → TS client via `tools/` codegen; cursor pagination; RFC 7807 problem+json errors; idempotency keys on POST; rate limits per key.

---

## 9. Security of Kavach itself (non-negotiable)

- Threat model doc (`docs/architecture/threat-model.md`) using STRIDE, reviewed each release.
- Scan workers: non-root, read-only FS, seccomp, gVisor, no cloud metadata access, CPU/mem/time limits, egress only via ScopeGuard proxy.
- Treat all scanner output as hostile (parser fuzzing, size limits, no HTML injection in reports — sanitize).
- Secrets: never logged; encrypted at rest (envelope encryption via KMS); short-lived job tokens.
- Supply chain: pinned deps, lockfiles, `pip-audit`, `cargo-audit`, `pnpm audit`, Trivy on images, **cosign-signed releases + SBOM** attached. (Dogfood: publish Kavach's own CBOM.)
- `SECURITY.md` with private disclosure channel and 90-day policy; enable GitHub private vulnerability reporting.
- Dogfooding: Kavach scans itself in CI.

---

## 10. Testing strategy

| Level | Tooling | What |
|-------|---------|------|
| Unit | pytest, vitest, cargo test | scoring, normalizers, policy, codemods |
| Property-based | Hypothesis | ScopeGuard (never allows private IPs), scoring monotonicity |
| Integration | pytest + testcontainers | DB, Redis, S3, scanner wrappers |
| Contract | schemathesis | OpenAPI vs implementation |
| E2E | Playwright + `labs/` | scan juice-shop, legacy-rsa-app, pq-enabled-app; assert expected score/findings |
| Agent evals | custom harness | recall / FP rate / **zero safety violations** |
| Fuzz | cargo-fuzz, atheris | gateway parsers, report parsers |
| Load | k6 | API + scan concurrency |
| Security | CodeQL, Semgrep, Trivy, gitleaks | in CI |

Coverage gates: ≥80% on `libs/*`, ≥90% on `kavach-policy` and `kavach-scoring`.

---

## 11. CI/CD & release

- **Conventional Commits** + `release-please` → automated changelog/versioning (SemVer).
- PR pipeline: lint (ruff, mypy --strict, eslint, clippy) → tests → build images → security scans → e2e on labs (nightly + on main).
- Release: build multi-arch images → push to GHCR → cosign sign → attach SBOM → publish `kavach-cli` to PyPI, SDKs to PyPI/npm/Go proxy, gateway binaries to GitHub Releases, Helm chart to OCI registry.
- Branching: trunk-based, short-lived branches, protected `main`, required reviews + CODEOWNERS.

---

## 12. Open-source setup & governance

- **License**: Apache-2.0 (max adoption). Use a **CLA** (not just DCO) from day one so you retain the option to relicense or add a commercial edition later — this matters because you plan to figure out monetization afterwards. Tell contributors upfront.
- Files: `CONTRIBUTING.md` (dev setup in 5 min), `CODE_OF_CONDUCT.md` (Contributor Covenant), `GOVERNANCE.md`, `SECURITY.md`, `ROADMAP.md`, issue/PR templates, "good first issue" labels.
- **Plugin ecosystem**: scanners via Python entry points (`kavach.scanners`), rules via `rules/` PRs. Make "write a Semgrep crypto rule" a 10-minute contribution — that's your community flywheel.
- Responsible-use notice in README + CLI banner: *only scan what you own or have written permission to test.*
- Name/trademark: check availability of "Kavach" (there is an Indian government cyber product called Kavach — **pick a more unique name before launch** to avoid confusion).

---

## 13. Bootstrap (day 0 → running skeleton)

```bash
# prerequisites: git, docker, uv, pnpm, rust (rustup), just
mkdir kavach && cd kavach && git init

# Python workspace
cat > pyproject.toml <<'EOF'
[project]
name = "kavach-workspace"
version = "0.0.0"
requires-python = ">=3.12"

[tool.uv.workspace]
members = ["apps/*", "libs/*", "sdks/python"]

[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
select = ["E","F","I","B","UP","S","C4","SIM","RUF"]

[tool.mypy]
strict = true
EOF

# JS workspace
cat > pnpm-workspace.yaml <<'EOF'
packages:
  - "apps/web"
  - "sdks/typescript"
EOF

# Rust workspace
cat > Cargo.toml <<'EOF'
[workspace]
members = ["services/pq-gateway"]
resolver = "2"
EOF
```

`justfile`:
```make
default: help
help:
    @just --list

dev:            # full stack
    docker compose -f deploy/compose/docker-compose.yml up --build

test:
    uv run pytest
    pnpm --filter web test
    cargo test --workspace

lint:
    uv run ruff check . && uv run mypy .
    pnpm --filter web lint
    cargo clippy --workspace -- -D warnings

migrate:
    uv run --package kavach-api alembic upgrade head

gen-client:     # OpenAPI → TS client
    uv run python tools/export_openapi.py > apps/web/openapi.json
    pnpm --filter web openapi-ts
```

`deploy/compose/docker-compose.yml` (core):
```yaml
services:
  postgres:
    image: postgres:16
    environment: { POSTGRES_DB: kavach, POSTGRES_USER: kavach, POSTGRES_PASSWORD: ${PG_PASSWORD} }
    volumes: [pgdata:/var/lib/postgresql/data]
    healthcheck: { test: ["CMD-SHELL", "pg_isready -U kavach"], interval: 5s, retries: 10 }
  redis:
    image: redis:7
  minio:
    image: minio/minio
    command: server /data --console-address ":9001"
    environment: { MINIO_ROOT_USER: ${MINIO_USER}, MINIO_ROOT_PASSWORD: ${MINIO_PASSWORD} }
    volumes: [miniodata:/data]
  api:
    build: { context: ../.., dockerfile: apps/api/Dockerfile }
    env_file: .env
    depends_on: { postgres: { condition: service_healthy }, redis: { condition: service_started } }
    ports: ["8000:8000"]
  worker:
    build: { context: ../.., dockerfile: apps/worker/Dockerfile }
    env_file: .env
    depends_on: [api, redis]
    security_opt: ["no-new-privileges:true"]
    # in prod: run scanner jobs with runtime: runsc (gVisor)
  web:
    build: { context: ../.., dockerfile: apps/web/Dockerfile }
    environment: { NEXT_PUBLIC_API_URL: http://localhost:8000 }
    ports: ["3000:3000"]
volumes: { pgdata: {}, miniodata: {} }
```

Scanner plugin interface (`libs/kavach-scanners/src/kavach_scanners/base.py`):
```python
from abc import ABC, abstractmethod
from typing import AsyncIterator

class Scanner(ABC):
    name: str
    version: str
    requires_verification: bool   # active scanners must set True

    @abstractmethod
    async def run(self, ctx: "ScanContext") -> AsyncIterator["RawFinding"]:
        """All network I/O MUST go through ctx.net (ScopeGuard-wrapped client)."""
```
Semgrep rule example (`rules/semgrep/python/crypto-rsa-keygen.yml`):
```yaml
rules:
  - id: kavach.python.rsa-keygen
    languages: [python]
    severity: WARNING
    message: RSA key generation detected — quantum-vulnerable (Shor). Plan migration to ML-KEM/ML-DSA or hybrid.
    pattern-either:
      - pattern: rsa.generate_private_key(...)
      - pattern: RSA.generate(...)
    metadata:
      kavach:
        algorithm: rsa
        quantum_status: vulnerable
        replacement: [ml-kem, ml-dsa]
        cwe: [CWE-327]
```

---

## 14. Roadmap (milestones with exit criteria)

### Phase 0 — Foundations (Week 1)
- [ ] Monorepo skeleton, CI, pre-commit, license, README, SECURITY.md
- [ ] Compose stack boots: postgres, redis, minio, api `/health`, web hello-world
- [ ] ADR-0001: stack decisions; ADR-0002: scope & consent model
**Exit**: `just dev` works on a fresh machine.

### Phase 1 — MVP "Scan → Score → CBOM" (Weeks 2–8)
- [ ] `kavach-core`, `kavach-policy` (ScopeGuard + ownership verification) with property tests
- [ ] TLS scanner: certs, protocols, ciphers, **PQ probe**
- [ ] Repo scanner: Semgrep crypto rules (Python/JS/Java/Go first) + Syft dependency crypto map
- [ ] `kavach-cbom` (CycloneDX 1.6 export + schema validation)
- [ ] `kavach-scoring` v1 + explainability output
- [ ] Web vuln baseline: Nuclei + ZAP baseline, normalizers, dedupe
- [ ] Agent **triage** (false-positive reduction) — first LLM feature, low risk
- [ ] CLI: `kavach scan <domain|repo>` local mode + server mode; JSON/Markdown/SARIF output
- [ ] Dashboard: targets, scan progress (WS), score card, CBOM table, findings list
- [ ] HTML/PDF report v1
- [ ] Labs: legacy-rsa-app, pq-enabled-app + e2e tests
**Exit**: public v0.1 — anyone can `pipx install kavach-cli && kavach scan example.com` and get score + CBOM in <5 min.

### Phase 2 — Remediate (Months 3–4)
- [ ] 2a: Config generators (nginx/Caddy/Envoy/HAProxy) + docs "Enable PQ TLS in 10 minutes"
- [ ] Codemods for Python/JS/Java; GitHub App PR bot
- [ ] Crypto-agility SDK (Python, then TS, Go)
- [ ] 2b: **Rust PQ Gateway** alpha: hybrid TLS termination, hot reload, metrics, telemetry to API
- [ ] Migration-plan page in dashboard
**Exit**: lab app goes from score ~20 → ~90 using only Kavach outputs.

### Phase 3 — Agentic Pentest (Months 4–6)
- [ ] Tool registry + policy engine + budget enforcement
- [ ] Recon → Planner → Executor → Validator graph; PoC generation
- [ ] OWASP Top 10 / API Top 10 coverage (IDOR, authz, injection, SSRF, misconfig)
- [ ] Attack chain builder + unified risk graph UI
- [ ] Eval harness gating releases; red-team the agent for prompt injection
- [ ] Sandbox hardening (gVisor), intrusive-mode opt-in flow
**Exit**: recall ≥70% on Juice Shop known set, FP <15%, **0 safety violations**.

### Phase 4 — Ecosystem & Scale (Months 6+)
- [ ] Plugin SDK + docs, community rules repo, compliance packs (CERT-In, RBI, DPDP)
- [ ] Multi-tenant hardening, SSO, Helm chart GA, Temporal migration
- [ ] SSH/IoT/mobile scanning, internal agent
- [ ] Hosted free-tier (rate-limited) to grow awareness; decide monetization using real usage data

---

## 15. Compliance & legal notes

- Active scanning of third-party targets without permission can be illegal (IT Act in India, CFAA in US, etc.). Ownership verification + ToS + audit logs are your protection and your users'.
- Vulnerability findings in third-party OSS discovered by Kavach: follow coordinated disclosure.
- LLM data handling: default to local/self-hosted models option; document exactly what leaves the user's environment.
- Crypto export/regulatory: PQC libs are widely distributed OSS, but check export-control notes for your jurisdiction/hosting before distributing binaries.

---

## 16. Success metrics (OSS phase)

- GitHub stars/forks, CLI installs/week, scans run (opt-in anonymous telemetry only, off by default)
- Time-to-first-score (target <5 min)
- Community rules/plugins merged per month
- Agent eval metrics (recall, FP, safety) trending the right way
- Number of real apps moved to hybrid-PQC via Kavach outputs (the metric that matters)

---

## 17. Build order cheat-sheet (for vibe-coding with an AI assistant)

Feed these one at a time, each with its relevant section of this doc:

1. "Create the monorepo skeleton from §5 and §13 with CI, pre-commit, and the docker-compose from §13."
2. "Implement `kavach-core` models from §6.4 and §7 with Alembic migrations."
3. "Implement `kavach-policy` ScopeGuard + ownership verification per §6.1, with Hypothesis tests."
4. "Implement the TLS scanner + PQ probe per §6.2, returning RawFinding/CryptoAsset."
5. "Implement `kavach-cbom` CycloneDX 1.6 exporter + validator."
6. "Implement `kavach-scoring` per §6.3 with unit tests and explainability output."
7. "Implement FastAPI routers per §8 and the Arq job pipeline."
8. "Implement the CLI local mode per §5 (`kavach scan`)."
9. "Build the Next.js dashboard pages per §5 using the generated TS client."
10. "Implement Semgrep rule pack + repo scanner."
11. "Implement Nuclei/ZAP wrappers + normalizers + dedupe."
12. "Implement the triage agent, then the pentest graph per §6.5 with the safety rules as hard constraints."
13. "Implement config generators, then the Rust gateway per §6.6."

> Rule of thumb: ship the smallest end-to-end slice (domain → score) first, then widen. A working `kavach scan` beats a perfect architecture.

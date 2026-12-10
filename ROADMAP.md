# KAVACH Roadmap

- **Phase 0 (Foundations)**: Monorepo skeleton, CI, Compose stack, ADRs.
- **Phase 1 (MVP — Scan → Score → CBOM)**: `kavach-core`, `kavach-policy` (`ScopeGuard`), TLS + PQ probe, Semgrep/Syft repo scanner, CycloneDX 1.6 CBOM, Quantum Readiness Score, CLI, Next.js dashboard, HTML/PDF reports, labs.
- **Phase 2 (Remediate)**: Config generators (nginx/Caddy/Envoy/HAProxy), codemods, PR bot, crypto-agility SDKs (Python/TS/Go), Rust `pq-gateway`.
- **Phase 3 (Agentic Pentest)**: LangGraph `Recon → Planner → Executor → Validator → Chainer → Reporter`, eval harness on Juice Shop.
- **Phase 4 (Ecosystem & Scale)**: Compliance packs (CERT-In, RBI, DPDP, NIST IR 8547), Helm GA, Temporal workflows.

# ADR-0001: Stack Decisions

- **Control Plane**: Python 3.12 + FastAPI + SQLAlchemy 2 + PostgreSQL 16 + Redis/Arq.
- **Web Dashboard**: Next.js 15 + TypeScript + Tailwind CSS.
- **PQ Gateway**: Rust (`tokio`, `hyper`, `rustls` + `aws-lc-rs` for `X25519MLKEM768`).
- **Principles**: Self-host first, few languages, boring infra.

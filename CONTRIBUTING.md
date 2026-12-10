# Contributing to KAVACH

Thank you for contributing to KAVACH!

## 5-Minute Dev Setup

Prerequisites: Python 3.12+, Node.js 22+, pnpm, Rust (optional, for `pq-gateway`), Docker (optional, for full stack).

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -e "libs/kavach-core[dev]"
pytest
```

## Contribution Guidelines

- **Conventional Commits**: `feat:`, `fix:`, `docs:`, `chore:`, `test:`, `refactor:`.
- **Dependency Direction**: `apps/*` → `libs/*` → `kavach-core`. Never introduce cycles.
- **Scanners**: Implement `kavach_scanners.base.Scanner` and route all network I/O through `ctx.net`.
- **Rules**: Adding a Semgrep rule in `rules/semgrep/<lang>/` or algorithm mapping in `rules/cbom-mappings/algorithms.yml` is a great first contribution!
- **CLA**: Contributors agree to our Contributor License Agreement (Apache-2.0 compatible).

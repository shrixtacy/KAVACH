# Enable Hybrid-PQC TLS in 10 Minutes

1. Run `kavach scan yourdomain.com` to establish your baseline Quantum Readiness Score and CBOM.
2. Generate a hybrid-PQC config: `kavach gateway config --server nginx --domain yourdomain.com`.
3. Re-run `kavach scan yourdomain.com` and verify `X25519MLKEM768` is negotiated.

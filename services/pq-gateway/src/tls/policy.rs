use crate::config::TlsConfig;
use crate::tls::hybrid::is_hybrid_pq_group;

pub fn validate_tls_policy(cfg: &TlsConfig) -> anyhow::Result<()> {
    if cfg.min_version != "1.3" {
        anyhow::bail!("pq-gateway requires TLS min_version '1.3' for hybrid-PQC");
    }
    if !cfg.groups.iter().any(|g| is_hybrid_pq_group(g)) {
        anyhow::bail!("pq-gateway requires at least one hybrid PQ group (e.g. X25519MLKEM768)");
    }
    Ok(())
}

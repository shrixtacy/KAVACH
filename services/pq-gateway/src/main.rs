mod config;
mod metrics;
mod proxy;
mod telemetry;
mod tls;

use std::env;
use tracing::{info, Level};

#[tokio::main]
async fn main() -> anyhow::Result<()> {
    tracing_subscriber::fmt().with_max_level(Level::INFO).init();
    let cfg_path = env::var("KAVACH_GATEWAY_CONFIG").unwrap_or_else(|_| "pq-gateway.yaml".into());
    info!("Starting KAVACH pq-gateway with config={cfg_path}");

    if std::path::Path::new(&cfg_path).exists() {
        let cfg = config::GatewayConfig::from_file(&cfg_path)?;
        tls::policy::validate_tls_policy(&cfg.tls)?;
        info!(
            "Loaded {} upstream(s); hybrid PQ groups: {:?}",
            cfg.upstreams.len(),
            cfg.tls.groups
        );
    } else {
        info!("No config file found at {cfg_path}; running in dry-run check mode.");
    }

    Ok(())
}

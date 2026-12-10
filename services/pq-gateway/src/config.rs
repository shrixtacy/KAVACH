use serde::Deserialize;
use std::fs;
use std::path::Path;

#[derive(Debug, Clone, Deserialize)]
pub struct GatewayConfig {
    pub listen: String,
    pub tls: TlsConfig,
    pub upstreams: Vec<UpstreamConfig>,
    pub telemetry: Option<TelemetryConfig>,
    pub metrics: Option<MetricsConfig>,
}

#[derive(Debug, Clone, Deserialize)]
pub struct TlsConfig {
    pub min_version: String,
    pub groups: Vec<String>,
    pub certs: Vec<CertConfig>,
}

#[derive(Debug, Clone, Deserialize)]
pub struct CertConfig {
    pub domain: String,
    pub cert: String,
    pub key: String,
}

#[derive(Debug, Clone, Deserialize)]
pub struct UpstreamConfig {
    pub name: String,
    pub address: String,
    pub match_rule: UpstreamMatch,
}

#[derive(Debug, Clone, Deserialize)]
pub struct UpstreamMatch {
    pub host: String,
}

#[derive(Debug, Clone, Deserialize)]
pub struct TelemetryConfig {
    pub kavach_api: String,
    pub token_file: String,
    pub report_interval: String,
}

#[derive(Debug, Clone, Deserialize)]
pub struct MetricsConfig {
    pub listen: String,
}

impl GatewayConfig {
    pub fn from_file<P: AsRef<Path>>(path: P) -> anyhow::Result<Self> {
        let raw = fs::read_to_string(path)?;
        let cfg: Self = serde_yaml::from_str(&raw)?;
        Ok(cfg)
    }
}

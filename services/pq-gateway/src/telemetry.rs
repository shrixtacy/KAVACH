use serde::Serialize;

#[derive(Debug, Serialize)]
pub struct GroupTelemetry {
    pub negotiated_group: String,
    pub tls_version: String,
    pub count: u64,
}

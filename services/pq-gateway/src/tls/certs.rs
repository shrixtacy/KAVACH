use anyhow::Result;
use std::path::Path;

pub fn verify_cert_paths(cert_path: &str, key_path: &str) -> Result<()> {
    if !Path::new(cert_path).exists() {
        anyhow::bail!("Certificate file not found: {cert_path}");
    }
    if !Path::new(key_path).exists() {
        anyhow::bail!("Private key file not found: {key_path}");
    }
    Ok(())
}

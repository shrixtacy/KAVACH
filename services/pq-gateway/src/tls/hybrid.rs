/// Hybrid post-quantum key exchange group definitions (FIPS 203 + X25519).
pub const DEFAULT_PQ_GROUP: &str = "X25519MLKEM768";

pub fn is_hybrid_pq_group(group: &str) -> bool {
    group.eq_ignore_ascii_case(DEFAULT_PQ_GROUP) || group.to_uppercase().contains("MLKEM")
}

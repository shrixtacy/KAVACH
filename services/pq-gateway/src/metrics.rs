use std::sync::atomic::{AtomicU64, Ordering};

pub static HANDSHAKES_TOTAL: AtomicU64 = AtomicU64::new(0);
pub static PQ_HANDSHAKES_TOTAL: AtomicU64 = AtomicU64::new(0);

pub fn render_prometheus_metrics() -> String {
    format!(
        "# TYPE kavach_gateway_handshakes_total counter\nkavach_gateway_handshakes_total {}\n\
         # TYPE kavach_gateway_pq_handshakes_total counter\nkavach_gateway_pq_handshakes_total {}\n",
        HANDSHAKES_TOTAL.load(Ordering::Relaxed),
        PQ_HANDSHAKES_TOTAL.load(Ordering::Relaxed),
    )
}

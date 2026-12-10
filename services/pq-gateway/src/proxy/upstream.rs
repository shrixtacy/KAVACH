use crate::config::UpstreamConfig;

pub fn select_upstream<'a>(upstreams: &'a [UpstreamConfig], host: &str) -> Option<&'a UpstreamConfig> {
    upstreams.iter().find(|u| u.match_rule.host.eq_ignore_ascii_case(host))
}

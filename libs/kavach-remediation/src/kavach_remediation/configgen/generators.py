"""PQ-TLS configuration generators for nginx, Caddy, Envoy, HAProxy, and Apache."""

from __future__ import annotations

from typing import Literal

ServerKind = Literal["nginx", "caddy", "envoy", "haproxy", "apache"]


def generate_pq_tls_config(
    server: ServerKind,
    *,
    domain: str,
    upstream: str = "http://127.0.0.1:8080",
    cert_path: str = "/etc/kavach/certs/server.crt",
    key_path: str = "/etc/kavach/certs/server.key",
) -> str:
    """Generate a hybrid-PQC (X25519MLKEM768) TLS configuration snippet."""
    if server == "nginx":
        return f"""# KAVACH Hybrid-PQC TLS Config for nginx (requires OpenSSL >= 3.5)
server {{
    listen 443 ssl http2;
    server_name {domain};

    ssl_certificate     {cert_path};
    ssl_certificate_key {key_path};

    ssl_protocols TLSv1.3;
    ssl_ecdh_curve X25519MLKEM768:X25519:secp256r1;
    ssl_prefer_server_ciphers off;

    location / {{
        proxy_pass {upstream};
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto https;
    }}
}}
"""
    if server == "caddy":
        return f"""# KAVACH Hybrid-PQC TLS Config for Caddy
{domain} {{
    tls {cert_path} {key_path} {{
        protocols tls1.3
        curves x25519mlkem768 x25519 secp256r1
    }}
    reverse_proxy {upstream}
}}
"""
    if server == "haproxy":
        return f"""# KAVACH Hybrid-PQC TLS Config for HAProxy (OpenSSL >= 3.5)
frontend https_front
    bind *:443 ssl crt {cert_path} ssl-min-ver TLSv1.3 curves X25519MLKEM768:X25519:P-256
    default_backend app_back

backend app_back
    server app1 {upstream.replace('http://', '').replace('https://', '')}
"""
    if server == "apache":
        return f"""# KAVACH Hybrid-PQC TLS Config for Apache httpd (OpenSSL >= 3.5)
<VirtualHost *:443>
    ServerName {domain}
    SSLEngine on
    SSLCertificateFile {cert_path}
    SSLCertificateKeyFile {key_path}
    SSLProtocol -all +TLSv1.3
    SSLOpenSSLConfCmd Groups X25519MLKEM768:X25519:secp256r1
    ProxyPass / {upstream}/
    ProxyPassReverse / {upstream}/
</VirtualHost>
"""
    if server == "envoy":
        return f"""# KAVACH Hybrid-PQC TLS Config for Envoy
static_resources:
  listeners:
    - name: listener_https
      address:
        socket_address: {{ address: 0.0.0.0, port_value: 443 }}
      filter_chains:
        - transport_socket:
            name: envoy.transport_sockets.tls
            typed_config:
              "@type": type.googleapis.com/envoy.extensions.transport_sockets.tls.v3.DownstreamTlsContext
              common_tls_context:
                tls_params:
                  tls_minimum_protocol_version: TLSv1_3
                  ecdh_curves: ["X25519MLKEM768", "X25519", "P-256"]
                tls_certificates:
                  - certificate_chain: {{ filename: "{cert_path}" }}
                    private_key: {{ filename: "{key_path}" }}
"""
    raise ValueError(f"Unsupported server kind: {server}")

"""Tests for config generators and codemods."""

from kavach_remediation import apply_python_crypto_codemod, generate_pq_tls_config


def test_generate_nginx_pq_config() -> None:
    cfg = generate_pq_tls_config("nginx", domain="app.example.com")
    assert "X25519MLKEM768" in cfg
    assert "TLSv1.3" in cfg
    assert "app.example.com" in cfg


def test_python_crypto_codemod() -> None:
    src = "digest = hashlib.md5(data).hexdigest()\n"
    updated, changes = apply_python_crypto_codemod(src)
    assert "hashlib.sha256(" in updated
    assert len(changes) == 1

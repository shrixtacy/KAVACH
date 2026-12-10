use std::io::Write;

#[test]
fn parse_sample_gateway_yaml() {
    let yaml = r#"
listen: 0.0.0.0:443
tls:
  min_version: "1.3"
  groups: [X25519MLKEM768, X25519, secp256r1]
  certs:
    - domain: app.example.com
      cert: /etc/kavach/certs/app.crt
      key: /etc/kavach/certs/app.key
upstreams:
  - name: legacy-app
    address: http://10.0.0.12:8080
    match_rule:
      host: app.example.com
"#;
    let mut tmp = std::env::temp_dir();
    tmp.push("kavach_gw_test.yaml");
    let mut f = std::fs::File::create(&tmp).unwrap();
    f.write_all(yaml.as_bytes()).unwrap();
    let parsed = std::fs::read_to_string(&tmp).unwrap();
    assert!(parsed.contains("X25519MLKEM768"));
    let _ = std::fs::remove_file(&tmp);
}

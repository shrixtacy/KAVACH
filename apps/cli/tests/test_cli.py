"""CLI tests using Typer CliRunner."""

from pathlib import Path

from typer.testing import CliRunner

from kavach_cli.main import app

runner = CliRunner()


def test_cli_scan_local_repo(tmp_path: Path) -> None:
    f = tmp_path / "sample.py"
    f.write_text("import hashlib\ndigest = hashlib.sha1(b'abc').hexdigest()\n")
    res = runner.invoke(app, ["scan", str(tmp_path), "--kind", "repo", "--output", "json"])
    assert res.exit_code == 0
    assert "Broken Classical Hash" in res.stdout


def test_cli_gateway_config() -> None:
    res = runner.invoke(app, ["gateway", "config", "--server", "nginx", "--domain", "app.local"])
    assert res.exit_code == 0
    assert "X25519MLKEM768" in res.stdout

"""End-to-end test against labs/legacy-rsa-app."""

from pathlib import Path

from kavach_cli.local_mode import run_local_scan


def test_e2e_legacy_rsa_lab_scores_below_100() -> None:
    lab_dir = Path(__file__).resolve().parents[2] / "labs" / "legacy-rsa-app"
    result, score, cbom = run_local_scan(str(lab_dir), kind="repo")
    assert len(result.findings) >= 1
    assert score.score < 100.0
    assert cbom["bomFormat"] == "CycloneDX"
    assert cbom["specVersion"] == "1.6"

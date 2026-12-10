"""Tests for worker scan job."""

from uuid import uuid4

import pytest

from kavach_worker.jobs.scan_job import run_scan_job


@pytest.mark.asyncio
async def test_worker_repo_scan_job(tmp_path) -> None:
    sample = tmp_path / "crypto.py"
    sample.write_text("import hashlib\nh = hashlib.md5(b'test')\n")
    res = await run_scan_job(
        {},
        scan_id=str(uuid4()),
        target_id=str(uuid4()),
        target_value=str(tmp_path),
        scanners=["repo"],
    )
    assert res["findings_count"] == 1
    assert res["assets_count"] == 1
    assert res["score"] < 100.0

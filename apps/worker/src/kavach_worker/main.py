"""Arq worker settings entrypoint."""

from __future__ import annotations

import os

from arq.connections import RedisSettings

from kavach_worker.jobs.scan_job import run_scan_job


class WorkerSettings:
    functions = [run_scan_job]
    redis_settings = RedisSettings.from_dsn(
        os.getenv("KAVACH_REDIS_URL", "redis://localhost:6379/0")
    )
    max_jobs = 10
    job_timeout = 300

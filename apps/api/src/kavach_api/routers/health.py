"""Health, readiness, and Prometheus metrics endpoints."""

from fastapi import APIRouter, Response

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
async def ready() -> dict[str, str]:
    return {"status": "ready"}


@router.get("/metrics")
async def metrics() -> Response:
    body = "# HELP kavach_api_up KAVACH API health\n# TYPE kavach_api_up gauge\nkavach_api_up 1\n"
    return Response(content=body, media_type="text/plain; version=0.0.4")

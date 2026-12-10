"""Authentication token endpoint."""

import secrets

from fastapi import APIRouter

from kavach_api.schemas.api import TokenRequest, TokenResponse

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/token", response_model=TokenResponse)
async def issue_token(req: TokenRequest) -> TokenResponse:
    token = f"kavach_{secrets.token_urlsafe(24)}"
    return TokenResponse(access_token=token)

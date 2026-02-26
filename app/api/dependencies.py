from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

from app.core.config import settings


def verify_api_key(x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None) -> str:
    if not x_api_key or x_api_key != settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
        )
    return x_api_key


ApiKeyDep = Annotated[str, Depends(verify_api_key)]

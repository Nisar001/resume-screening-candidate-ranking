from fastapi import Header, HTTPException, status
from typing import Optional


def get_user_context(x_user_id: Optional[str] = Header(None)) -> str:
    if not x_user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-User-Id header for multi-tenant isolation",
        )
    return x_user_id

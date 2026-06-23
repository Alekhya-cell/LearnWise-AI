"""Clerk JWT authentication for FastAPI."""
import os
from typing import Optional
from fastapi import Depends, HTTPException, Request, status
from jose import jwt, JWTError
import httpx
import json

CLERK_PUBLISHABLE_KEY = os.environ.get("CLERK_PUBLISHABLE_KEY", "")
CLERK_SECRET_KEY = os.environ.get("CLERK_SECRET_KEY", "")

# Cache JWKS
_jwks_cache: Optional[dict] = None


def _get_clerk_domain() -> str:
    """Extract Clerk Frontend API from publishable key."""
    if CLERK_PUBLISHABLE_KEY.startswith("pk_test_"):
        slug = CLERK_PUBLISHABLE_KEY[len("pk_test_"):]
        import base64
        try:
            decoded = base64.b64decode(slug + "==").decode("utf-8").rstrip("\x00")
            return decoded.rstrip("$")
        except Exception:
            pass
    return "clerk.accounts.dev"


async def _fetch_jwks() -> dict:
    """Fetch JWKS from Clerk."""
    global _jwks_cache
    if _jwks_cache:
        return _jwks_cache
    domain = _get_clerk_domain()
    url = f"https://{domain}/.well-known/jwks.json"
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, timeout=10.0)
        resp.raise_for_status()
        _jwks_cache = resp.json()
        return _jwks_cache


async def verify_clerk_token(request: Request) -> str:
    """Extract and verify Clerk session token, return clerk_id."""
    auth_header = request.headers.get("Authorization", "")
    token = None

    if auth_header.startswith("Bearer "):
        token = auth_header[7:]
    else:
        # Try cookie
        token = request.cookies.get("__session") or request.cookies.get("__clerk_db_jwt")

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token",
        )

    try:
        jwks = await _fetch_jwks()
        # Decode header to get kid
        header = jwt.get_unverified_header(token)
        kid = header.get("kid")
        # Find matching key
        key = None
        for k in jwks.get("keys", []):
            if k.get("kid") == kid:
                key = k
                break
        if not key:
            raise HTTPException(status_code=401, detail="Invalid token key")

        payload = jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            options={"verify_aud": False},
        )
        sub = payload.get("sub")
        if not sub:
            raise HTTPException(status_code=401, detail="Invalid token payload")
        return sub
    except JWTError as e:
        raise HTTPException(status_code=401, detail=f"Token verification failed: {e}")


async def get_current_user_id(request: Request) -> str:
    """FastAPI dependency: returns the clerk_id of the authenticated user."""
    return await verify_clerk_token(request)


async def get_optional_user_id(request: Request) -> Optional[str]:
    """FastAPI dependency: returns clerk_id or None if not authenticated."""
    try:
        return await verify_clerk_token(request)
    except HTTPException:
        return None

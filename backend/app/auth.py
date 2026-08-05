"""
Lightweight, single-shared-password access gate - not a full user system.
Anyone with the password gets one opaque bearer token, valid until the
server restarts (tokens live in memory, not a database - see the note in
the Phase 11 writeup for why that's an intentional MVP limitation).
"""
import secrets

from fastapi import Header, HTTPException

from app.config import settings

_active_tokens: set[str] = set()


def create_token() -> str:
    token = secrets.token_urlsafe(32)
    _active_tokens.add(token)
    return token


def verify_password(password: str) -> bool:
    return secrets.compare_digest(password, settings.app_password)


def require_auth(authorization: str | None = Header(None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Missing or invalid Authorization header")
    token = authorization.removeprefix("Bearer ")
    if token not in _active_tokens:
        raise HTTPException(401, "Invalid or expired session - please log in again")
    return token

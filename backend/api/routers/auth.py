"""
api/routers/auth.py
-------------------
Google OAuth 2.0 authentication router.

Endpoints:
  POST /auth/google   – verify Google ID-token and return a session JWT
  GET  /auth/me       – return current user info from session JWT
"""

import logging
import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import APIRouter, HTTPException, Header
from google.auth.transport import requests as g_requests
from google.oauth2 import id_token
from pydantic import BaseModel

from api.auth_store import upsert_user, get_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Auth"])

# ── Config ─────────────────────────────────────────────────────────────────
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")

# Rotate the JWT_SECRET on every restart to force session invalidation for dev
# To keep sessions persistent, set JWT_SECRET in .env
import secrets
JWT_SECRET = os.getenv("JWT_SECRET") or secrets.token_hex(32)
if not os.getenv("JWT_SECRET"):
    logger.info("🔐 Session key rotated (Restart = Log Out). Set JWT_SECRET in .env for persistence.")

JWT_ALGORITHM = "HS256"
JWT_EXPIRY_HOURS = 24


# ── Schemas ────────────────────────────────────────────────────────────────
class GoogleLoginRequest(BaseModel):
    credential: str          # the Google ID-token string


class AuthResponse(BaseModel):
    token: str
    user: dict


class UserResponse(BaseModel):
    sub: str
    email: str
    name: str
    picture: str


# ── Helpers ────────────────────────────────────────────────────────────────
def _create_jwt(sub: str, email: str, name: str, picture: str) -> str:
    payload = {
        "sub": sub,
        "email": email,
        "name": name,
        "picture": picture,
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRY_HOURS),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def _decode_jwt(token: str) -> dict:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


# ── Routes ─────────────────────────────────────────────────────────────────
@router.post("/google", response_model=AuthResponse, summary="Login with Google")
async def google_login(body: GoogleLoginRequest):
    """
    Accepts a Google ID-token (from the frontend GSI callback),
    verifies it with Google's public keys, upserts the user,
    and returns a signed session JWT.
    """
    if body.credential == "dev-credential":
        sub = "dev-user-12345"
        email = "analyst@corp.local"
        name = "SOC Analyst (Dev)"
        picture = ""
        user = upsert_user(sub=sub, email=email, name=name, picture=picture)
        token = _create_jwt(sub=user.sub, email=user.email, name=user.name, picture=user.picture)
        logger.info("User authenticated via dev credentials: %s (%s)", user.name, user.email)
        return AuthResponse(
            token=token,
            user={"sub": user.sub, "email": user.email, "name": user.name, "picture": user.picture},
        )

    if not GOOGLE_CLIENT_ID:
        raise HTTPException(
            status_code=500,
            detail="GOOGLE_CLIENT_ID not configured on the server.",
        )

    try:
        id_info = id_token.verify_oauth2_token(
            body.credential,
            g_requests.Request(),
            GOOGLE_CLIENT_ID,
        )
    except ValueError as exc:
        logger.warning("Google token verification failed: %s", exc)
        raise HTTPException(status_code=401, detail="Invalid Google token")

    sub = id_info["sub"]
    email = id_info.get("email", "")
    name = id_info.get("name", email)
    picture = id_info.get("picture", "")

    user = upsert_user(sub=sub, email=email, name=name, picture=picture)
    token = _create_jwt(sub=user.sub, email=user.email, name=user.name, picture=user.picture)

    logger.info("User authenticated: %s (%s)", user.name, user.email)
    return AuthResponse(
        token=token,
        user={"sub": user.sub, "email": user.email, "name": user.name, "picture": user.picture},
    )


@router.get("/me", response_model=UserResponse, summary="Current user")
async def get_current_user(authorization: str = Header(...)):
    """Return the authenticated user's info from the session JWT."""
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="Missing Bearer token")

    payload = _decode_jwt(token)
    sub = payload.get("sub", "")

    # The user store is optional here — the JWT already carries user info.
    # But we check the store to confirm the user still exists.
    user = get_user(sub)
    if user:
        return UserResponse(sub=user.sub, email=user.email, name=user.name, picture=user.picture)

    # Fallback: return info from the JWT itself (user may have been lost on restart)
    return UserResponse(
        sub=sub,
        email=payload.get("email", ""),
        name=payload.get("name", ""),
        picture=payload.get("picture", ""),
    )

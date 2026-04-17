"""
api/auth_store.py
-----------------
Simple in-memory user store for Google OAuth users.
Keyed by Google 'sub' (subject identifier).

For a PBL demo this is sufficient; swap for SQLite / Postgres later.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class User:
    sub: str                     # Google unique user ID
    email: str
    name: str
    picture: str = ""
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    last_login: str = field(default_factory=lambda: datetime.utcnow().isoformat())


# ── In-memory store ────────────────────────────────────────────────────────
_users: dict[str, User] = {}


def upsert_user(sub: str, email: str, name: str, picture: str = "") -> User:
    """Create a new user or update last_login for an existing one."""
    if sub in _users:
        _users[sub].last_login = datetime.utcnow().isoformat()
        return _users[sub]
    user = User(sub=sub, email=email, name=name, picture=picture)
    _users[sub] = user
    return user


def get_user(sub: str) -> User | None:
    return _users.get(sub)

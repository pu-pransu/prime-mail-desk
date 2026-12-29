"""Logins for the test version: sign up with a @powerup.money email and a password.

Stored in ~/.pmd/users.json with salted PBKDF2 hashes (never the password itself).
The email is not verified yet; real verification (Google sign-in) comes with the AWS move.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import threading

from . import config

DOMAIN = "@powerup.money"
_lock = threading.Lock()
_ITER = 200_000


def _path():
    return config.HOME / "users.json"


def _load() -> dict:
    p = _path()
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def _save(users: dict) -> None:
    config.HOME.mkdir(parents=True, exist_ok=True)
    p = _path()
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(users, indent=1), encoding="utf-8")
    tmp.replace(p)
    p.chmod(0o600)


def _hash(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _ITER).hex()


def secret_key() -> bytes:
    """Key that signs login cookies; made once and kept in ~/.pmd."""
    p = config.HOME / "secret_key"
    if not p.exists():
        config.HOME.mkdir(parents=True, exist_ok=True)
        p.write_bytes(secrets.token_bytes(32))
        p.chmod(0o600)
    return p.read_bytes()


def signup(email: str, name: str, password: str) -> dict:
    email = (email or "").strip().lower()
    name = (name or "").strip()
    if not re.fullmatch(r"[a-z0-9._%+-]+" + re.escape(DOMAIN), email):
        raise ValueError(f"Use your {DOMAIN} email.")
    if not name:
        raise ValueError("Add your name.")
    if len(password or "") < 8:
        raise ValueError("Use a password of at least 8 characters.")
    with _lock:
        users = _load()
        if email in users:
            raise ValueError("That email already has an account. Log in instead.")
        salt = os.urandom(16)
        users[email] = {"name": name, "salt": salt.hex(), "hash": _hash(password, salt)}
        _save(users)
    return {"email": email, "name": name}


def login(email: str, password: str) -> dict:
    email = (email or "").strip().lower()
    u = _load().get(email)
    if not u or not hmac.compare_digest(u["hash"], _hash(password or "", bytes.fromhex(u["salt"]))):
        raise ValueError("Wrong email or password.")
    return {"email": email, "name": u["name"]}


def names() -> dict:
    return {e: u["name"] for e, u in _load().items()}


def is_admin(email: str) -> bool:
    """Admins are listed in ~/.pmd/config.env as PMD_ADMINS=a@powerup.money,b@powerup.money"""
    admins = {a.strip().lower() for a in (config.setting("PMD_ADMINS") or "").split(",") if a.strip()}
    return (email or "").lower() in admins

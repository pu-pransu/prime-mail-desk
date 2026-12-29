"""Where the app keeps its private files, and its settings.

Everything private lives in ~/.pmd (override with PMD_HOME), never in the repo:
    config.env            settings, one KEY=value per line (API key, PMD_SHARE, port)
    client_secret.json    the Google OAuth client (Desktop app) downloaded from Google Cloud
    token_gmail.json      Prateek's Gmail sign-in (made by `python -m app.google_auth gmail`)
    token_sheets.json     the Customer 360 reader's sign-in (`python -m app.google_auth sheets`)
    sessions/             one JSON per email thread: every draft, correction and saved version
"""
import os
import pathlib

HOME = pathlib.Path(os.environ.get("PMD_HOME", "~/.pmd")).expanduser()
SESSIONS = HOME / "sessions"
CLIENT_SECRET = HOME / "client_secret.json"
REPO = pathlib.Path(__file__).resolve().parent.parent

# Customer 360 common file (read-only). Never the frozen sheet starting 1lNcSo76.
C360_COMMON_ID = "1h1RnNdoFDI2CR8dvM1SscUh1Xb0_nogICZfJwLmlLCk"
FROZEN_PREFIX = "1lNcSo76"


def load_env() -> None:
    """Read ~/.pmd/config.env into the environment (existing variables win)."""
    path = HOME / "config.env"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def setting(name: str, default: str = "") -> str:
    return os.environ.get(name, default)

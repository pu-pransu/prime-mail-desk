"""One-time Google sign-in, and the saved credentials the app uses afterwards.

    python -m app.google_auth gmail    # Prateek signs in: read mail + create drafts
    python -m app.google_auth sheets   # someone with Customer 360 access signs in: read-only

A browser window opens once. The token is saved in ~/.pmd and refreshed silently after that.
The app never asks for permission to send mail.
"""
import sys

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from . import config

SCOPES = {
    # readonly: read threads without changing read/unread state. compose: create/update drafts.
    "gmail": ["https://www.googleapis.com/auth/gmail.readonly",
              "https://www.googleapis.com/auth/gmail.compose"],
    "sheets": ["https://www.googleapis.com/auth/spreadsheets.readonly",
               "https://www.googleapis.com/auth/drive.readonly"],
}


def token_path(kind: str):
    return config.HOME / f"token_{kind}.json"


def credentials(kind: str) -> Credentials:
    path = token_path(kind)
    if not path.exists():
        raise RuntimeError(f"Not signed in for {kind}. Run: python -m app.google_auth {kind}")
    creds = Credentials.from_authorized_user_file(str(path), SCOPES[kind])
    if not creds.valid:
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            path.write_text(creds.to_json(), encoding="utf-8")
        else:
            raise RuntimeError(f"The {kind} sign-in has expired. Run: python -m app.google_auth {kind}")
    return creds


def sign_in(kind: str) -> None:
    if not config.CLIENT_SECRET.exists():
        sys.exit(f"Put the OAuth client file at {config.CLIENT_SECRET} first (see docs/test-setup.md).")
    flow = InstalledAppFlow.from_client_secrets_file(str(config.CLIENT_SECRET), SCOPES[kind])
    creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
    config.HOME.mkdir(parents=True, exist_ok=True)
    path = token_path(kind)
    path.write_text(creds.to_json(), encoding="utf-8")
    path.chmod(0o600)
    print(f"Signed in for {kind}. Saved to {path}")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in SCOPES:
        sys.exit("Usage: python -m app.google_auth gmail|sheets")
    sign_in(sys.argv[1])

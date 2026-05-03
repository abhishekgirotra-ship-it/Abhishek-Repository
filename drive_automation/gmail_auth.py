"""Authentication helpers for Gmail API."""

from __future__ import annotations

from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
import pickle

GMAIL_SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.send",
]

_TOKEN_PATH = Path(".gmail_token.pickle")


def get_gmail_credentials(
    client_secrets_file: str = "client_secrets.json",
    token_path: Path = _TOKEN_PATH,
) -> Credentials:
    """Load or refresh Gmail OAuth 2.0 credentials, prompting the user if needed."""
    creds = None
    if token_path.exists():
        with open(token_path, "rb") as fh:
            creds = pickle.load(fh)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(client_secrets_file, GMAIL_SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_path, "wb") as fh:
            pickle.dump(creds, fh)

    return creds

"""Authentication helpers for Google Drive API.

Two supported flows:
  1. OAuth 2.0 (desktop / interactive) — good for personal Drive access.
  2. Service account             — good for CI / server automation.
"""

from __future__ import annotations

import os
from pathlib import Path

from google.oauth2 import service_account
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import pickle

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]

# Where the OAuth token is cached between runs
_TOKEN_PATH = Path(".drive_token.pickle")


def get_oauth_credentials(
    client_secrets_file: str = "client_secrets.json",
    token_path: Path = _TOKEN_PATH,
) -> Credentials:
    """Load or refresh OAuth 2.0 credentials, prompting the user if needed."""
    creds = None
    if token_path.exists():
        with open(token_path, "rb") as fh:
            creds = pickle.load(fh)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(client_secrets_file, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_path, "wb") as fh:
            pickle.dump(creds, fh)

    return creds


def get_service_account_credentials(
    service_account_file: str | None = None,
    subject: str | None = None,
) -> Credentials:
    """Load service-account credentials.

    Args:
        service_account_file: Path to the JSON key file.
                              Falls back to GOOGLE_APPLICATION_CREDENTIALS env var.
        subject: Email of the user to impersonate (domain-wide delegation only).
    """
    key_file = service_account_file or os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if not key_file:
        raise ValueError(
            "Provide service_account_file or set GOOGLE_APPLICATION_CREDENTIALS"
        )
    creds = service_account.Credentials.from_service_account_file(key_file, scopes=SCOPES)
    if subject:
        creds = creds.with_subject(subject)
    return creds

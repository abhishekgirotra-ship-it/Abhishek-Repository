"""Download or export file content from Google Drive."""

from __future__ import annotations

import io

from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# Google Docs → plain text export map
EXPORT_MIME_MAP = {
    "application/vnd.google-apps.document": "text/plain",
    "application/vnd.google-apps.spreadsheet": "text/csv",
    "application/vnd.google-apps.presentation": "text/plain",
    "application/vnd.google-apps.drawing": "image/png",
}

# Binary types we download directly
DIRECT_DOWNLOAD_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    "text/plain",
    "text/csv",
    "text/html",
    "image/png",
    "image/jpeg",
}


def read_file(credentials, file_meta: dict) -> bytes | None:
    """Return raw bytes for a Drive file, or None if unsupported."""
    service = build("drive", "v3", credentials=credentials)
    mime = file_meta.get("mimeType", "")
    file_id = file_meta["id"]

    if mime in EXPORT_MIME_MAP:
        return _export(service, file_id, EXPORT_MIME_MAP[mime])
    if mime in DIRECT_DOWNLOAD_TYPES:
        return _download(service, file_id)
    return None


def _export(service, file_id: str, export_mime: str) -> bytes:
    buf = io.BytesIO()
    request = service.files().export_media(fileId=file_id, mimeType=export_mime)
    downloader = MediaIoBaseDownload(buf, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()
    return buf.getvalue()


def _download(service, file_id: str) -> bytes:
    buf = io.BytesIO()
    request = service.files().get_media(fileId=file_id)
    downloader = MediaIoBaseDownload(buf, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()
    return buf.getvalue()

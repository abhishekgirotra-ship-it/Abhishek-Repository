"""Recursively walk every folder in Google Drive and yield file metadata."""

from __future__ import annotations

import time
from typing import Generator

from googleapiclient.discovery import build

FOLDER_MIME = "application/vnd.google-apps.folder"

# Fields fetched for every file
FILE_FIELDS = (
    "id, name, mimeType, size, createdTime, modifiedTime, "
    "owners, parents, webViewLink, exportLinks, trashed"
)


def _build_service(credentials):
    return build("drive", "v3", credentials=credentials)


def list_files_in_folder(
    service,
    folder_id: str = "root",
    *,
    include_trashed: bool = False,
    page_size: int = 100,
) -> Generator[dict, None, None]:
    """Yield every file (non-folder) directly inside *folder_id*."""
    query = f"'{folder_id}' in parents and mimeType != '{FOLDER_MIME}'"
    if not include_trashed:
        query += " and trashed = false"

    page_token = None
    while True:
        resp = (
            service.files()
            .list(
                q=query,
                fields=f"nextPageToken, files({FILE_FIELDS})",
                pageSize=page_size,
                pageToken=page_token,
            )
            .execute()
        )
        yield from resp.get("files", [])
        page_token = resp.get("nextPageToken")
        if not page_token:
            break


def list_subfolders(service, folder_id: str = "root") -> list[dict]:
    query = (
        f"'{folder_id}' in parents "
        f"and mimeType = '{FOLDER_MIME}' "
        "and trashed = false"
    )
    resp = (
        service.files()
        .list(
            q=query,
            fields=f"files({FILE_FIELDS})",
            pageSize=1000,
        )
        .execute()
    )
    return resp.get("files", [])


def walk_drive(
    credentials,
    root_folder_id: str = "root",
    *,
    include_trashed: bool = False,
    delay_seconds: float = 0.1,
) -> Generator[tuple[list[str], list[dict], list[dict]], None, None]:
    """Walk the Drive tree depth-first.

    Yields (breadcrumb_path, folders, files) for each folder visited,
    similar to os.walk.
    """
    service = _build_service(credentials)
    yield from _walk(service, root_folder_id, [], include_trashed, delay_seconds)


def _walk(
    service,
    folder_id: str,
    breadcrumb: list[str],
    include_trashed: bool,
    delay: float,
) -> Generator[tuple[list[str], list[dict], list[dict]], None, None]:
    files = list(list_files_in_folder(service, folder_id, include_trashed=include_trashed))
    subfolders = list_subfolders(service, folder_id)
    yield breadcrumb, subfolders, files
    time.sleep(delay)
    for folder in subfolders:
        yield from _walk(
            service,
            folder["id"],
            breadcrumb + [folder["name"]],
            include_trashed,
            delay,
        )

"""Search the local Drive index without hitting the API."""

from __future__ import annotations

import re
from fnmatch import fnmatch
from pathlib import Path

from .indexer import load_index


def search(
    index_or_path,
    *,
    name_pattern: str | None = None,
    mime_type: str | None = None,
    path_contains: str | None = None,
    modified_after: str | None = None,
    min_size_bytes: int = 0,
    max_results: int | None = None,
) -> list[dict]:
    """Filter files in the index by various criteria.

    Args:
        index_or_path: Loaded index dict, or a path to drive_index.json.
        name_pattern:  Glob pattern matched against filename (e.g. "*.pdf").
        mime_type:     Substring matched against MIME type (e.g. "spreadsheet").
        path_contains: Substring matched against the file's Drive folder path.
        modified_after: ISO-8601 date string; only files modified after this.
        min_size_bytes: Minimum file size in bytes.
        max_results:   Cap on the number of results returned.
    """
    if not isinstance(index_or_path, dict):
        index_or_path = load_index(index_or_path)

    results = []
    for f in index_or_path["files"]:
        if name_pattern and not fnmatch(f["name"], name_pattern):
            continue
        if mime_type and mime_type not in f["mime_type"]:
            continue
        if path_contains and path_contains not in f["path"]:
            continue
        if modified_after and f["modified"] < modified_after:
            continue
        if f["size_bytes"] < min_size_bytes:
            continue
        results.append(f)
        if max_results and len(results) >= max_results:
            break

    return results


def summarize(index_or_path) -> dict:
    """Return a high-level summary of the Drive index."""
    if not isinstance(index_or_path, dict):
        index_or_path = load_index(index_or_path)

    by_type: dict[str, int] = {}
    by_owner: dict[str, int] = {}

    for f in index_or_path["files"]:
        mt = f["mime_type"].split("/")[-1]
        by_type[mt] = by_type.get(mt, 0) + 1
        for owner in f["owners"]:
            by_owner[owner] = by_owner.get(owner, 0) + 1

    return {
        "total_files": index_or_path["total_files"],
        "total_folders": index_or_path["total_folders"],
        "total_size_mb": round(index_or_path["total_size_bytes"] / 1_048_576, 2),
        "generated_at": index_or_path["generated_at"],
        "by_mime_type": dict(sorted(by_type.items(), key=lambda x: -x[1])),
        "by_owner": by_owner,
    }

"""Build and persist a full JSON index of every file in Google Drive."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from .walker import walk_drive


def build_index(
    credentials,
    output_path: str | Path = "drive_index.json",
    root_folder_id: str = "root",
    *,
    include_trashed: bool = False,
    verbose: bool = True,
) -> dict:
    """Walk the entire Drive and save a JSON index.

    Returns the index dict.
    """
    index = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "root_folder_id": root_folder_id,
        "total_files": 0,
        "total_folders": 0,
        "total_size_bytes": 0,
        "folders": {},
        "files": [],
    }

    for breadcrumb, subfolders, files in walk_drive(
        credentials, root_folder_id, include_trashed=include_trashed
    ):
        path_str = "/" + "/".join(breadcrumb) if breadcrumb else "/"
        if verbose:
            print(f"  Scanning {path_str}  ({len(files)} files, {len(subfolders)} folders)")

        index["folders"][path_str] = {
            "file_count": len(files),
            "subfolder_count": len(subfolders),
        }
        index["total_folders"] += 1

        for f in files:
            size = int(f.get("size", 0) or 0)
            index["total_size_bytes"] += size
            index["files"].append(
                {
                    "id": f["id"],
                    "name": f["name"],
                    "path": path_str,
                    "full_path": path_str.rstrip("/") + "/" + f["name"],
                    "mime_type": f.get("mimeType", ""),
                    "size_bytes": size,
                    "created": f.get("createdTime", ""),
                    "modified": f.get("modifiedTime", ""),
                    "web_link": f.get("webViewLink", ""),
                    "owners": [o.get("emailAddress", "") for o in f.get("owners", [])],
                }
            )
            index["total_files"] += 1

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(index, indent=2, ensure_ascii=False))

    if verbose:
        mb = index["total_size_bytes"] / 1_048_576
        print(f"\nIndex written to {output_path}")
        print(f"  Files : {index['total_files']}")
        print(f"  Folders: {index['total_folders']}")
        print(f"  Total size: {mb:.1f} MB")

    return index


def load_index(path: str | Path = "drive_index.json") -> dict:
    return json.loads(Path(path).read_text())

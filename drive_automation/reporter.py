"""Generate human-readable reports from the Drive index."""

from __future__ import annotations

from pathlib import Path

from .indexer import load_index
from .searcher import summarize, search


def print_summary(index_or_path) -> None:
    if not isinstance(index_or_path, dict):
        index_or_path = load_index(index_or_path)
    s = summarize(index_or_path)
    print("=" * 60)
    print("Google Drive Summary")
    print("=" * 60)
    print(f"Generated : {s['generated_at']}")
    print(f"Files     : {s['total_files']}")
    print(f"Folders   : {s['total_folders']}")
    print(f"Total size: {s['total_size_mb']} MB")
    print()
    print("Files by type:")
    for mime, count in list(s["by_mime_type"].items())[:15]:
        print(f"  {mime:<45} {count:>5}")
    print()
    print("Files by owner:")
    for owner, count in s["by_owner"].items():
        print(f"  {owner:<45} {count:>5}")
    print("=" * 60)


def print_file_list(files: list[dict], limit: int = 50) -> None:
    print(f"{'Name':<50} {'Size':>10}  Modified")
    print("-" * 80)
    for f in files[:limit]:
        size = f"{f['size_bytes'] // 1024:,} KB" if f["size_bytes"] else "   —"
        print(f"{f['name'][:49]:<50} {size:>10}  {f['modified'][:10]}")
    if len(files) > limit:
        print(f"  … and {len(files) - limit} more")


def export_csv(index_or_path, output_path: str = "drive_files.csv") -> None:
    """Export all files to CSV for use in Excel / Sheets."""
    import csv
    if not isinstance(index_or_path, dict):
        index_or_path = load_index(index_or_path)

    fields = ["name", "path", "mime_type", "size_bytes", "created", "modified",
              "owners", "web_link", "id"]
    with open(output_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for f in index_or_path["files"]:
            row = dict(f)
            row["owners"] = "; ".join(f.get("owners", []))
            writer.writerow(row)
    print(f"CSV written to {output_path} ({index_or_path['total_files']} rows)")

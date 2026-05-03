#!/usr/bin/env python3
"""End-to-end Google Drive automation CLI.

Usage examples
--------------
# Build a full index of your Drive (OAuth, interactive):
  python run.py index

# Build index using a service account:
  python run.py index --sa-key /path/to/key.json

# Search the index for PDFs:
  python run.py search --mime pdf

# Search for files containing 'salary' in the name:
  python run.py search --name "*salary*"

# Print a drive summary:
  python run.py summary

# Export all file metadata to CSV:
  python run.py export-csv

# Read (print) the content of a specific file by ID:
  python run.py read <FILE_ID>

# Download a file to disk:
  python run.py download <FILE_ID> --out ./downloads/
"""

import argparse
import sys
from pathlib import Path

INDEX_PATH = Path("drive_index.json")


def cmd_index(args):
    from drive_automation.auth import get_oauth_credentials, get_service_account_credentials
    from drive_automation.indexer import build_index

    creds = (
        get_service_account_credentials(args.sa_key, args.subject)
        if args.sa_key
        else get_oauth_credentials(args.secrets)
    )
    build_index(creds, output_path=INDEX_PATH, verbose=True)


def cmd_summary(args):
    from drive_automation.reporter import print_summary
    print_summary(INDEX_PATH)


def cmd_search(args):
    from drive_automation.searcher import search
    from drive_automation.reporter import print_file_list

    results = search(
        INDEX_PATH,
        name_pattern=args.name,
        mime_type=args.mime,
        path_contains=args.path,
        modified_after=args.after,
        min_size_bytes=args.min_size * 1024 if args.min_size else 0,
        max_results=args.limit,
    )
    print(f"Found {len(results)} file(s)\n")
    print_file_list(results, limit=args.limit or 200)


def cmd_export_csv(args):
    from drive_automation.reporter import export_csv
    export_csv(INDEX_PATH, output_path=args.out)


def cmd_read(args):
    from drive_automation.auth import get_oauth_credentials, get_service_account_credentials
    from drive_automation.reader import read_file

    creds = (
        get_service_account_credentials(args.sa_key, args.subject)
        if args.sa_key
        else get_oauth_credentials(args.secrets)
    )
    meta = {"id": args.file_id, "mimeType": args.mime or ""}
    data = read_file(creds, meta)
    if data is None:
        print("Unsupported MIME type — cannot read content.", file=sys.stderr)
        sys.exit(1)
    try:
        sys.stdout.write(data.decode("utf-8"))
    except UnicodeDecodeError:
        sys.stdout.buffer.write(data)


def cmd_send_drafts(args):
    from drive_automation.gmail_auth import get_gmail_credentials
    from drive_automation.gmail_sender import approval_flow

    creds = get_gmail_credentials(args.secrets)
    approval_flow(creds)


def cmd_download(args):
    from drive_automation.auth import get_oauth_credentials, get_service_account_credentials
    from drive_automation.reader import read_file
    from drive_automation.indexer import load_index
    from drive_automation.searcher import search

    creds = (
        get_service_account_credentials(args.sa_key, args.subject)
        if args.sa_key
        else get_oauth_credentials(args.secrets)
    )

    # Look up metadata from the index
    index = load_index(INDEX_PATH)
    matches = [f for f in index["files"] if f["id"] == args.file_id]
    if not matches:
        print(f"File {args.file_id} not found in index. Re-run 'index' first.")
        sys.exit(1)

    meta = {"id": matches[0]["id"], "mimeType": matches[0]["mime_type"]}
    data = read_file(creds, meta)
    if data is None:
        print("Unsupported MIME type.")
        sys.exit(1)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / matches[0]["name"]
    out_file.write_bytes(data)
    print(f"Downloaded → {out_file}  ({len(data):,} bytes)")


# ── shared auth args ──────────────────────────────────────────────────────────
def _add_auth_args(p):
    p.add_argument("--secrets", default="client_secrets.json",
                   help="OAuth client-secrets JSON (default: client_secrets.json)")
    p.add_argument("--sa-key", help="Service-account key JSON (skips OAuth)")
    p.add_argument("--subject", help="Email to impersonate (service-account only)")


def main():
    parser = argparse.ArgumentParser(
        description="Google Drive end-to-end automation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # index
    p_index = sub.add_parser("index", help="Walk Drive and build drive_index.json")
    _add_auth_args(p_index)
    p_index.set_defaults(func=cmd_index)

    # summary
    p_summary = sub.add_parser("summary", help="Print Drive summary from index")
    p_summary.set_defaults(func=cmd_summary)

    # search
    p_search = sub.add_parser("search", help="Search the index")
    p_search.add_argument("--name", help="Glob pattern on filename (e.g. '*.pdf')")
    p_search.add_argument("--mime", help="MIME-type substring (e.g. 'spreadsheet')")
    p_search.add_argument("--path", help="Drive path substring to filter by folder")
    p_search.add_argument("--after", help="ISO date; only files modified after this")
    p_search.add_argument("--min-size", type=int, help="Minimum size in KB")
    p_search.add_argument("--limit", type=int, default=50, help="Max results (default 50)")
    p_search.set_defaults(func=cmd_search)

    # export-csv
    p_csv = sub.add_parser("export-csv", help="Export all files to CSV")
    p_csv.add_argument("--out", default="drive_files.csv", help="Output CSV path")
    p_csv.set_defaults(func=cmd_export_csv)

    # read
    p_read = sub.add_parser("read", help="Print file content to stdout")
    p_read.add_argument("file_id", help="Drive file ID")
    p_read.add_argument("--mime", help="Override MIME type (optional)")
    _add_auth_args(p_read)
    p_read.set_defaults(func=cmd_read)

    # send-drafts
    p_sd = sub.add_parser("send-drafts", help="Review and send Gmail drafts with one-step approval")
    p_sd.add_argument("--secrets", default="client_secrets.json",
                      help="OAuth client-secrets JSON (default: client_secrets.json)")
    p_sd.set_defaults(func=cmd_send_drafts)

    # download
    p_dl = sub.add_parser("download", help="Download a file by ID to disk")
    p_dl.add_argument("file_id", help="Drive file ID")
    p_dl.add_argument("--out", default="downloads", help="Output directory (default: downloads/)")
    _add_auth_args(p_dl)
    p_dl.set_defaults(func=cmd_download)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

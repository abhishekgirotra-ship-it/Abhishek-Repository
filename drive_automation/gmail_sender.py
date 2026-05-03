"""List Gmail drafts and send them with one-step user approval."""

from __future__ import annotations

import base64
import textwrap
from email.parser import BytesParser

from googleapiclient.discovery import build


def _build_service(credentials):
    return build("gmail", "v1", credentials=credentials)


def _parse_headers(raw_headers: list[dict]) -> dict[str, str]:
    return {h["name"]: h["value"] for h in raw_headers}


def _snippet(mime_bytes: bytes, max_chars: int = 120) -> str:
    """Extract a short plain-text preview from a raw RFC-2822 message."""
    try:
        msg = BytesParser().parsebytes(mime_bytes)
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                payload = part.get_payload(decode=True) or b""
                text = payload.decode("utf-8", errors="replace").strip()
                text = " ".join(text.split())
                return text[:max_chars] + ("…" if len(text) > max_chars else "")
    except Exception:
        pass
    return ""


def list_drafts(credentials) -> list[dict]:
    """Return a list of draft summaries (id, to, subject, body preview)."""
    service = _build_service(credentials)

    resp = service.users().drafts().list(userId="me", maxResults=50).execute()
    draft_stubs = resp.get("drafts", [])
    if not draft_stubs:
        return []

    drafts = []
    for stub in draft_stubs:
        draft = (
            service.users()
            .drafts()
            .get(userId="me", id=stub["id"], format="full")
            .execute()
        )
        msg = draft.get("message", {})
        headers = _parse_headers(msg.get("payload", {}).get("headers", []))

        # Best-effort body preview: try to decode the raw message
        raw_draft = (
            service.users()
            .drafts()
            .get(userId="me", id=stub["id"], format="raw")
            .execute()
        )
        raw_bytes = base64.urlsafe_b64decode(raw_draft["message"]["raw"] + "==")
        preview = _snippet(raw_bytes)

        drafts.append(
            {
                "id": stub["id"],
                "to": headers.get("To", "(no recipient)"),
                "subject": headers.get("Subject", "(no subject)"),
                "preview": preview,
            }
        )

    return drafts


def send_draft(credentials, draft_id: str) -> dict:
    """Send a single draft. Returns the sent-message resource."""
    service = _build_service(credentials)
    return (
        service.users()
        .drafts()
        .send(userId="me", body={"id": draft_id})
        .execute()
    )


def approval_flow(credentials) -> None:
    """Interactive approval flow: list drafts → user picks which to send."""
    print("\nFetching your Gmail drafts…")
    drafts = list_drafts(credentials)

    if not drafts:
        print("No drafts found.")
        return

    print(f"\nYou have {len(drafts)} draft(s):\n")
    for i, d in enumerate(drafts, 1):
        print(f"  [{i}] To: {d['to']}")
        print(f"      Subject: {d['subject']}")
        if d["preview"]:
            wrapped = textwrap.fill(d["preview"], width=70, initial_indent="      ", subsequent_indent="      ")
            print(wrapped)
        print()

    print("Which drafts do you want to send?")
    print("  • Enter numbers separated by spaces (e.g. 1 3)")
    print("  • Type 'all' to send every draft")
    print("  • Type 'none' or press Enter to cancel")

    choice = input("\n> ").strip().lower()

    if not choice or choice == "none":
        print("No emails sent.")
        return

    if choice == "all":
        to_send = drafts
    else:
        try:
            indices = [int(x) - 1 for x in choice.split()]
            to_send = [drafts[i] for i in indices if 0 <= i < len(drafts)]
        except ValueError:
            print("Invalid input — no emails sent.")
            return

    if not to_send:
        print("No valid drafts selected.")
        return

    print(f"\nSending {len(to_send)} email(s)…")
    sent = 0
    for d in to_send:
        try:
            send_draft(credentials, d["id"])
            print(f"  ✓ Sent  →  {d['to']}  |  {d['subject']}")
            sent += 1
        except Exception as exc:
            print(f"  ✗ Failed → {d['to']}  |  {d['subject']}  ({exc})")

    print(f"\nDone. {sent}/{len(to_send)} email(s) sent.")

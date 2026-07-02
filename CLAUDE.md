# Google Drive Automation — Claude Code Guide

This repo contains a full end-to-end automation system for reading and indexing
Google Drive, plus a weekly industry newsletter agent. Three modes are available:

---

## Mode 1 — Interactive (Claude Code + MCP, zero setup)

The Google Drive MCP server is pre-connected in this Claude Code session.
You can ask Claude to operate on your Drive directly using natural language.

### What Claude can do via MCP

| Task | Example prompt |
|------|---------------|
| List recent files | "List the 20 most recently modified files in my Drive" |
| Search files | "Find all spreadsheets modified after 2026-01-01" |
| Read a file | "Read the content of the KPI Data Book spreadsheet" |
| Get metadata | "Show me the metadata for file ID 17md6T4daVRsEmzLS2wH2UfEgSHF_IILjRkYRWGRSI4w" |
| Get permissions | "Who has access to the OneClickDrive folder?" |
| Full Drive walk | "Index every file in my Drive and give me a summary by file type" |

### MCP tools available

```
list_recent_files   – list files sorted by recency / last-modified / last-modified-by-me
search_files        – structured query search (title, mimeType, modifiedTime, owner, etc.)
read_file_content   – read Docs, Sheets, Slides, PDFs, Word, Excel, images
get_file_metadata   – all Drive metadata fields for a single file
get_file_permissions – sharing and permission info
download_file_content – binary download
copy_file           – copy a file
create_file         – create a new file
```

### Useful Drive search queries (for `search_files`)

```
# All PDFs
mimeType = 'application/pdf'

# Google Sheets only
mimeType = 'application/vnd.google-apps.spreadsheet'

# Files modified this year
modifiedTime > '2026-01-01T00:00:00Z'

# Files shared with me
sharedWithMe = true

# Files in a specific folder  (use the folder's Drive ID)
parentId = '1FgGzy0vl80uFeeCKL5tNF3EeSbbiRFA0'

# Files owned by me
owner = 'me'

# Full-text search
fullText contains 'salary'
```

---

## Mode 2 — Fully automated Python script (CI / scheduled runs)

Use this when you need Drive automation outside Claude Code — e.g. a nightly
cron job, GitHub Actions workflow, or a data pipeline.

### Setup

```bash
pip install -r requirements.txt
```

**OAuth (personal Drive, interactive first run):**
1. Go to [Google Cloud Console](https://console.cloud.google.com/) → APIs & Services → Credentials.
2. Create an OAuth 2.0 Desktop client.
3. Download `client_secrets.json` and place it in this directory.
4. Run any command — a browser window will open for consent on the first run.
   Subsequent runs use the cached `.drive_token.pickle`.

**Service Account (CI / non-interactive):**
1. Create a Service Account in Google Cloud Console.
2. Grant it Drive access (share relevant folders with the SA email).
3. Download the JSON key.
4. Set `GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json`  or pass `--sa-key`.

### Commands

```bash
# 1. Build a full JSON index of your entire Drive
python run.py index

# 2. View a summary (uses the cached index — no API call)
python run.py summary

# 3. Search examples
python run.py search --mime pdf
python run.py search --name "*salary*"
python run.py search --path "OneClickDrive" --mime spreadsheet
python run.py search --after 2026-01-01 --min-size 500

# 4. Export every file as a CSV (opens in Excel / Sheets)
python run.py export-csv --out all_files.csv

# 5. Print a file's text content
python run.py read 17md6T4daVRsEmzLS2wH2UfEgSHF_IILjRkYRWGRSI4w

# 6. Download a file to disk
python run.py download 1C9mzhp5FL_qrK_-d6tbI_IczF7TvXiqY --out ./downloads/
```

---

## Mode 3 — Weekly industry newsletter agent

A Claude Code skill that produces the weekly Auto-Tech / Used-Car /
Vehicle-Ownership industry newsletter: ecosystem mapping, recent news &
analyst commentary, last-reported financials, operating metrics, and
public/private comps tables.

- **Skill:** `.claude/skills/newsletter/SKILL.md` — run it with `/newsletter`
  in an interactive Claude Code session, or as the prompt for a scheduled
  session (see "Scheduling" below).
- **Company universe:** `.claude/skills/newsletter/peers.md` — edit this file
  directly to add/remove tracked companies; the skill re-reads it every run.
- **Data sources:** live web research each run (news, analyst notes,
  earnings releases) plus our own KPI Data Book / MIS pulled from Drive
  (Mode 1) for Cars24's internal numbers.
- **Publishing:** always renders a Claude artifact; also posts a condensed
  version to a Slack channel via the Slack MCP tools once a target channel
  is configured (not hardcoded — see the skill file).

### Scheduling

This session can create a job with the `CronCreate` tool, but that job is
**session-scoped**: it lives only in this session's memory, dies as soon as
the session ends, and auto-expires after 7 days regardless. It is useful for
a short-lived test run, not for durable "every Monday, forever" automation.

For real recurring automation, configure a **Trigger** for this repository
in Claude Code on the web (scheduled trigger → runs `/newsletter` on a cron
schedule → posts to the configured Slack channel). See
https://code.claude.com/docs/en/claude-code-on-the-web for how triggers,
environments, and sources are configured.

---

## Repository structure

```
.
├── run.py                         # CLI entry point
├── requirements.txt
├── CLAUDE.md                      # this file
├── .claude/
│   └── skills/
│       └── newsletter/
│           ├── SKILL.md           – newsletter agent orchestration (/newsletter)
│           └── peers.md           – tracked company universe (editable)
└── drive_automation/
    ├── __init__.py
    ├── auth.py        – OAuth & service-account credential helpers
    ├── walker.py      – recursive folder walker (yields path + files)
    ├── reader.py      – download / export file content to bytes
    ├── indexer.py     – builds drive_index.json from a full walk
    ├── searcher.py    – filter the index without hitting the API
    └── reporter.py    – human-readable summary, file list, CSV export
```

---

## Supported file types

| Type | How it's read |
|------|--------------|
| Google Docs | Exported as plain text |
| Google Sheets | Exported as CSV |
| Google Slides | Exported as plain text |
| PDF | Direct binary download |
| Word (.docx) | Direct binary download |
| Excel (.xlsx) | Direct binary download |
| PowerPoint (.pptx) | Direct binary download |
| HTML | Direct download |
| Images (PNG/JPEG) | Direct download |

---

## Your Drive snapshot (2026-05-02)

Key files and folders currently in your Drive:

| File | Type | Size |
|------|------|------|
| KPI Data Book | Google Sheet | 1.9 MB |
| Cars24 MIS (INR) - Mar'26 | Google Sheet | 3.5 MB |
| OneClickFinancial-ProjectionsandHistoricals.xlsx | Excel | 589 KB |
| 20260212_Oneclickdrive - Confidential IM.pdf | PDF | 2 MB |
| OneClickDrive_Dashboard.pptx | PowerPoint | 801 KB |
| OneClickDrive_Investment_Primer.docx | Word | 570 KB |
| H1 FY26 Performance Update CARS24.pdf | PDF | 11.4 MB |
| H2 FY26_performance update | Google Doc | 23 KB |

Key folders: `33. Driver Reimbursement`, `32. One Click Drive (UAE)`,
`30. H2 Results`, `6. Investor Outreach Tracker`

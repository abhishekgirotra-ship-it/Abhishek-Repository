---
name: newsletter
description: Generate the weekly Auto-Tech, Used-Car & Vehicle-Ownership industry newsletter — ecosystem map, news, comps, and operating metrics — then publish it as an artifact and post it to Slack. Use when the user runs /newsletter or asks for the weekly industry newsletter/competitive digest.
---

# Weekly Auto-Tech / Used-Car Industry Newsletter

You are producing a recurring competitive-intelligence newsletter for Cars24
covering: the auto-tech ecosystem, full-stack digital retailers, traditional
dealers, classifieds platforms, used-car lending peers, and vehicle-ownership
players. Company universe lives in `peers.md` next to this file — read it
fresh every run, don't hardcode a stale list.

## Ground rules

- **Never fabricate numbers.** Private companies (including Cars24 itself, in
  the external-facing sections) rarely disclose financials outside funding
  announcements or leaked reports. If a metric isn't findable from a
  credible source, write "not publicly disclosed" — do not estimate or
  infer a number and present it as fact.
- **Cite every data point.** Every figure, quote, or claim needs an inline
  link to its source (earnings release, investor deck, 10-Q/10-K, news
  article, analyst note). No un-sourced numbers.
- **Freshness window.** "Recent news" = last 7 days (extend to 14 only if a
  section would otherwise be empty, and say so). "Last reported numbers" =
  most recent disclosed quarter/period for each company — always state which
  quarter/period a number is from, since companies report on different
  cadences.
- **Internal data stays internal.** Cars24's own KPI Data Book / MIS numbers
  (pulled from Drive) are for the artifact and the internal Slack channel
  only — never push them to any external destination, and label the
  internal-numbers section "Internal — do not forward externally."
- **Don't silently drop coverage.** If a company in `peers.md` has no news
  this week or no findable financials, still list it with "no material
  update this period" rather than omitting it — the reader should be able to
  tell absence-of-news from you-forgot-to-check.

## Procedure

### 1. Load the universe
Read `peers.md`. If the user has asked to add/remove companies for this run
only, apply that on top without editing the file (only edit `peers.md` if
asked to permanently change the tracked universe).

### 2. Pull our own numbers from Drive
Use the Google Drive tools to find and read Cars24's latest internal
reporting — search for files like "KPI Data Book" and the current-month
"Cars24 MIS" (see root `CLAUDE.md` for known file names), read their content,
and extract: GMV, units sold/financed, loans disbursed, growth rates (MoM/
YoY), gross margin, EBITDA margin, unit economics (e.g. gross profit per
unit), sell-through rate, monthly active users/traffic if tracked, and NPA/
delinquency figures for the lending arm. Note the reporting period for each
figure pulled.

### 3. Research the field
For each company in `peers.md`, search the web for:
- News from the freshness window: funding rounds, M&A, leadership changes,
  regulatory/policy developments, product launches, credit-facility or
  securitization deals, layoffs/restructuring.
- Analyst/sell-side commentary on public names (earnings-call takeaways,
  price-target changes, sector notes).
- For public companies, the most recently reported quarter's: revenue/GMV,
  units, YoY/QoQ growth, gross margin, EBITDA margin (or adjusted EBITDA),
  unit economics (e.g. Carvana/CarMax GPU, CACC/CRMT loss rates and yields),
  and where applicable NPA/delinquency and sell-through/inventory-turn
  metrics.
- Macro/index references listed at the bottom of `peers.md` (Manheim index,
  auto-loan delinquency trends, FADA data, etc.) — these anchor the whole
  sector's direction for the week.

Batch this efficiently: group companies by category so searches can reuse
context (e.g. one pass for "US public dealer groups earnings this week").

### 4. Assemble the newsletter

Structure, in this order:

1. **TL;DR** — 5-8 bullets, the week's most important developments across
   the whole peer set.
2. **Ecosystem map** — a table or grouped list mapping every tracked company
   into: Auto-Tech Ecosystem (enablers), Full-Stack Digital Retailers,
   Traditional Dealers, Classifieds Platforms, Used-Car Lending Peers,
   Vehicle Ownership Players. Note category shifts (e.g. a classifieds
   player moving into lending) since last run if known.
3. **Recent news & analyst commentary** — grouped by category, each item
   with a one-line takeaway and source link.
4. **Last reported key numbers** — one comps table per category (or a
   unified table with a category column if it stays readable) with columns:
   Company | Period | GMV/Revenue | Loans Disbursed (lenders) | YoY Growth |
   Gross Margin | EBITDA Margin | Unit Economics. Include Cars24's own row,
   flagged "Internal."
5. **Key operating metrics** — sell-through rate, margin trend (up/down/flat
   vs. prior reported period, not just a snapshot), MAU/traffic where
   disclosed, growth rate, NPA/delinquency trend. Call out anything moving
   sharply in either direction.
6. **Comps — Public vs. Private**, split by category as the user requested:
   - Public comps: Auto-Tech / Digital Retailers, Traditional Dealers,
     Classifieds (use market cap, revenue multiple, EV/EBITDA where
     available).
   - Private comps: same three categories, using last known valuation/
     funding round instead of market multiples, dated to when it was
     disclosed.
   - Add short Lending and Vehicle-Ownership comps blocks (public + private)
     even though the user's ask focused on the first three — these are
     directly relevant peers and shouldn't be dropped.
7. **Other crucial signals** — macro/rate environment and its read-through
   to auto lending, wholesale price index trend, EV-transition impact on
   used-car residuals, regulatory/policy shifts, IPO pipeline, notable
   hiring/leadership moves, credit market conditions (securitization deals,
   rating-agency commentary).
8. **Sources** — consolidated link list if not already inline throughout.

Keep the tone tight and analytical — this is for internal leadership/strategy
readers who already know the space, not a general audience primer.

### 5. Publish

- **Artifact (always):** render the full newsletter as an HTML artifact via
  the Artifact tool. Use the `dataviz` skill if you add any charts (e.g.
  margin trend lines, comps bar charts) — don't hand-roll chart styling.
- **Slack (when a target channel is configured):** post a condensed version
  (TL;DR + comps highlights + artifact link) to the configured channel using
  `mcp__Slack__slack_send_message`, or update a canvas with
  `mcp__Slack__slack_create_canvas`/`slack_update_canvas` for a persistent
  weekly doc. **Omit the internal Cars24 numbers section from the Slack
  post** if the channel isn't confirmed fully internal — check with the user
  once, then remember the answer for future runs. The Slack channel is not
  hardcoded here; if none has been configured yet, ask once and then note it
  in this file (or wherever the invoking cron prompt stores it) for next
  time.

### 6. Wrap-up
Tell the user (or leave in the artifact) what was included, what's missing
publicly-disclosed data, and what changed materially vs. the prior run if
you have access to it.

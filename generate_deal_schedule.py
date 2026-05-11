#!/usr/bin/env python3
"""
Generates a formula-driven Excel deal payment schedule.

Structure decoded from the deal sheet (values in AED):
  - Total Deal Value : 170,000,000
  - Payment 1 (40%) : 68,000,000  — Jul 26, balance = 102,000,000
  - Interest        : 5% p.a. on 25% tranche (42,500,000) → 177,083/month
                      charged for 23 months Jul 26 – May 28
  - Payment 2 (25%) : 42,500,000  — Jun 28, balance = 59,500,000
  - Payment 3 (25%) : 42,500,000  — Jun 29, balance = 17,000,000
  - Subject to terms (10%): 17,000,000 — on EBITDA trigger, balance = 0

Talib monthly salary: 100,000 AED (starts from the Interest period).
"""

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Deal Schedule"

# ── Style helpers ──────────────────────────────────────────────────────────
_thin = Side(style='thin')
_bdr  = Border(left=_thin, right=_thin, top=_thin, bottom=_thin)

def s(r, c, *, val=None, fmt='General', bold=False, color="000000",
      bg=None, align='left', wrap=False, border=True):
    cl = ws.cell(row=r, column=c)
    if val is not None:
        cl.value = val
    cl.number_format = fmt
    cl.font = Font(bold=bold, color=color)
    if bg:
        cl.fill = PatternFill("solid", fgColor=bg)
    cl.alignment = Alignment(horizontal=align, vertical='center', wrap_text=wrap)
    if border:
        cl.border = _bdr
    return cl

# ── Column widths ──────────────────────────────────────────────────────────
for col, w in zip("ABCDEFGH", [10, 22, 12, 18, 14, 22, 18, 28]):
    ws.column_dimensions[col].width = w

# ── Parameters (rows 1-3) ──────────────────────────────────────────────────
s(1,1,val="Values (in AED)",        bold=True, border=False)
s(1,2,val=170_000_000,              fmt='#,##0', border=False)
s(1,4,val="Total Interest",         bold=True, border=False)
# E1 receives SUMIF formula after data rows are written
s(1,6,val="Interest Rate (p.a.)",   bold=True, border=False)
s(1,7,val=0.05,                     fmt='0%',  border=False)

s(2,1,val="Talib Monthly Salary (AED)", bold=True, border=False)
s(2,2,val=100_000,                      fmt='#,##0', border=False)

s(3,1,val="Interest Base  (= 25% of Deal Value)", bold=True, border=False)
s(3,2,val="=B1*0.25",                              fmt='#,##0', border=False)
ws.cell(row=3, column=3).value = (
    "← interest accrues on this deferred tranche only (cleared when Payment 2 is made)"
)

# ── Header row (row 5) ─────────────────────────────────────────────────────
HDR = 5
ws.row_dimensions[HDR].height = 32
HDRS = [
    "Month", "Description", "Payment %", "Payments (AED)",
    "Talib Salary", "Interest On Balance", "Balance (AED)",
    "EBITDA Milestone Trigger",
]
for c, h in enumerate(HDRS, 1):
    s(HDR, c, val=h, bold=True, color="FFFFFF", bg="1F4E79",
      align='center', wrap=True)

# ── Data rows ──────────────────────────────────────────────────────────────
DR  = HDR + 1    # first data row = 6
DV  = "$B$1"     # deal value
RT  = "$G$1"     # interest rate
SL  = "$B$2"     # salary
IB  = "$B$3"     # interest base

# (month_label, description, pct_or_None, row_type, ebitda_or_None)
SCHED = []
SCHED.append(("Jul 26", "Payment 1", 0.40, "pay1", None))

for m, y in [
    ("Jul",26),("Aug",26),("Sep",26),("Oct",26),("Nov",26),("Dec",26),
    ("Jan",27),("Feb",27),("Mar",27),("Apr",27),("May",27),("Jun",27),
    ("Jul",27),("Aug",27),("Sep",27),("Oct",27),("Nov",27),("Dec",27),
    ("Jan",28),("Feb",28),("Mar",28),("Apr",28),("May",28),
]:
    SCHED.append((f"{m} {y}", "Interest", None, "int", None))

SCHED.append(("Jun 28", "Payment 2", 0.25, "pay2", 90_000_000))

for m, y in [
    ("Jul",28),("Aug",28),("Sep",28),("Oct",28),("Nov",28),("Dec",28),
    ("Jan",29),("Feb",29),("Mar",29),("Apr",29),("May",29),
]:
    SCHED.append((f"{m} {y}", "", None, "sal", None))

SCHED.append(("Jun 29", "Payment 3",       0.25, "pay3",  185_000_000))
SCHED.append(("",       "Subject to terms",0.10, "final", 185_000_000))

# Colour palette
BG = {
    "pay1":  "BDD7EE",   # blue
    "pay2":  "BDD7EE",
    "pay3":  "BDD7EE",
    "int":   "DEEAF1",   # pale teal
    "sal":   "F2F2F2",   # light grey
    "final": "FCE4D6",   # soft orange
}

pay1_row = pay2_row = pay3_row = None

for i, (mon, desc, pct, rtype, ebitda) in enumerate(SCHED):
    r   = DR + i
    bg  = BG[rtype]
    bld = rtype in ("pay1", "pay2", "pay3", "final")
    ws.row_dimensions[r].height = 16

    # A – Month
    s(r, 1, val=mon,  bold=bld, bg=bg, align='center')

    # B – Description
    s(r, 2, val=desc, bold=bld, bg=bg)

    # C – Payment %
    if pct is not None:
        s(r, 3, val=pct, fmt='0%', bold=True, bg=bg, align='center')
    else:
        s(r, 3, bg=bg)

    # D – Payments
    if pct is not None:
        s(r, 4, val=f"={DV}*C{r}", fmt='#,##0', bold=True, bg=bg, align='right')
    else:
        s(r, 4, bg=bg)

    # E – Talib Salary
    if rtype in ("int", "sal", "pay2", "pay3"):
        s(r, 5, val=f"={SL}", fmt='#,##0', bg=bg, align='right')
    else:
        s(r, 5, bg=bg)

    # F – Interest On Balance
    if rtype == "int":
        s(r, 6, val=f"={IB}*{RT}/12", fmt='#,##0', bg=bg, align='right')
    else:
        s(r, 6, val="-", bg=bg, align='center')

    # G – Balance
    if rtype == "pay1":
        pay1_row = r
        s(r, 7, val=f"={DV}-D{r}", fmt='#,##0', bold=True, bg=bg, align='right')
    elif rtype == "pay2":
        pay2_row = r
        s(r, 7, val=f"=G{pay1_row}-D{r}", fmt='#,##0', bold=True, bg=bg, align='right')
    elif rtype == "pay3":
        pay3_row = r
        s(r, 7, val=f"=G{pay2_row}-D{r}", fmt='#,##0', bold=True, bg=bg, align='right')
    elif rtype == "final":
        s(r, 7, val=f"=G{pay3_row}-D{r}", fmt='#,##0', bg=bg, align='right')
    else:
        s(r, 7, bg=bg)

    # H – EBITDA Milestone Trigger
    if ebitda is not None:
        s(r, 8, val=ebitda, fmt='#,##0', bold=True, bg=bg, align='right')
    else:
        s(r, 8, bg=bg)

# ── Total Interest formula in E1 ───────────────────────────────────────────
last_r = DR + len(SCHED) - 1
ws['E1'].value  = f'=SUMIF(B{DR}:B{last_r},"Interest",F{DR}:F{last_r})'
ws['E1'].number_format = '#,##0'
ws['E1'].font   = Font(bold=True)

# ── Deal Terms ─────────────────────────────────────────────────────────────
TS = last_r + 3
ws.merge_cells(f"A{TS}:H{TS}")
c = ws.cell(row=TS, column=1, value="Deal Terms")
c.font      = Font(bold=True, size=12, underline="single")
c.alignment = Alignment(horizontal='left', vertical='center')
ws.row_dimensions[TS].height = 22

TERMS = [
    "Deal value includes AED 35m net balance. Any amount above AED 35m is to be taken out by "
    "the seller before closing.",
    "From Payment 1 to be done within 60 days of deal closing date.",
    "All payments will be made through post dated cheques from the UAE entity. Exact guarantee "
    "structure to be agreed.",
    "The final 10% payment will be paid when the AED 185m EBITDA target is reached.",
    "Due diligence and closing will be under exclusivity for up to 60 days.",
    "Talib will have full decision making authority over Alba Cars, including all operational and "
    "EBITDA impacting matters. If this authority is breached, the final 10% becomes payable at "
    "the 4 year mark.",
    "Interest payments will not reduce or impact EBITDA.",
    "The 4 year plan starts from the month when EBITDA reached Aug-Sept-Oct baseline levels.",
    "Inventory health at the time of acquisition should be similar to Aug-Sept-Oct levels. "
    "This can be achieved through a provisioning or ageing structure, to be agreed.",
    "The Payment 2 and Payment 3 will get triggered when either respective timeline or cumulative "
    "EBITDA from plan start month reaches respective milestone target, whichever is earlier.",
]

for j, term in enumerate(TERMS):
    tr = TS + 1 + j
    ws.merge_cells(f"A{tr}:H{tr}")
    c = ws.cell(row=tr, column=1, value=f"   •   {term}")
    c.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
    ws.row_dimensions[tr].height = 36

# ── Freeze header rows ─────────────────────────────────────────────────────
ws.freeze_panes = 'A6'

# ── Save ───────────────────────────────────────────────────────────────────
OUT = "/home/user/Abhishek-Repository/deal_payment_schedule.xlsx"
wb.save(OUT)
print(f"Saved: {OUT}")

# Notes

## Q1 2026 net income (2026-01-01 to 2026-03-31)

- _TBD_

## Assumptions

**Inactive accounts are still reported**
- JE-008 ($2,500.10, 2026-01-20) is posted to inactive account 6300
- Assume 6300 was active when posted, deactivated later
- `is_active` only blocks new postings; statement never filters on it

**Date range is inclusive on both ends**
- `start <= date <= end`, compared as dates, not strings
- Q1 has entries on both edges: JE-007 (01-01), JE-021/022/023 (03-31)
- `start > end` → 400; `start == end` → valid single day
- No activity in range → all sections shown with zero totals

**Only `posted` entries count**
- Allowlist on `status == "posted"`; any other status is excluded
- Excluded: JE-009 (void, duplicate), JE-025 (void, returned check), JE-019 (draft, $5,000 bonus)
- Including JE-019 would understate Q1 net income by $5,000

**Entries reported as recorded, by entry date (no re-accrual)**
- JE-007: $9,000 Jan–Mar rent lands fully on 01-01, not spread $3,000/month
- JE-004: $12,000 annual subscription hits only balance sheet accounts; revenue comes from the monthly $1,000 recognition entries

## Decisions

Full calculation rules and account → section map: [STATEMENT_LOGIC.md](STATEMENT_LOGIC.md)
Response shape: Pydantic models in `app/models.py`; interactive docs at `/docs`

**How each account's amount is calculated**
- Revenue accounts: `credit − debit`; expense accounts: `debit − credit`

**Every income statement account is always listed**
- Accounts with no activity in range show 0.00
- Keeps the layout the same for any date range

**Bad input → 400**
- Missing `start`/`end`, malformed date (not `YYYY-MM-DD`), or `start > end`

## How I checked the numbers

- _TBD_

## Where AI helped / where I did not trust it

- Helped: used AI as a sounding board; it surfaced edge-case scenarios in the ledger and I decided how to handle each, e.g.
  - Draft JE-019 dated in Q1: include or exclude?
  - JE-008 posted to inactive account 6300: report it?
  - Entries on 01-01 and 03-31: inclusive or exclusive range?
  - Returns/discounts in 4900: how they affect the revenue total
- Pushed back: AI said we couldn't tell if JE-008 was posted before or after 6300 was deactivated; I argued a posted entry implies the account was active at posting time, which is the stronger justification for including it

## What I would do next

- Draft preview toggle (e.g. `?include_drafts=true`), labeled as unapproved
- Validate ledger on load: every entry balances (debits = credits), every line references a known account
  - In production, the ledger system would most likely already enforce this upstream

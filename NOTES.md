# Notes

## Q1 2026 net income (2026-01-01 to 2026-03-31)

- **Net income: −$44,480.14** (a loss; shown as (44,480.14))
- Gross profit $23,577.75 − operating expenses $68,100.07 = operating income −$44,522.32, plus $42.18 interest income

## Assumptions

**Posted entries to an inactive account still count**
- JE-008 ($2,500.10, 2026-01-20) is posted to 6300 Marketing (legacy), which is now `is_active: false`
- Assume 6300 was active when posted, deactivated later
- `is_active` only blocks new postings; the statement never filters on it, so 6300 is listed like any other account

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
Response shape: [CONTRACT.md](CONTRACT.md); interactive docs at `/docs`

**How each account's amount is calculated**
- Revenue accounts: `credit − debit`; expense accounts: `debit − credit`

**Every income statement account is always listed**
- Accounts with no activity in range show 0.00
- Keeps the layout the same for any date range

**Bad input → 422 or 400**
- Missing or malformed date (not `YYYY-MM-DD`) → 422, FastAPI's built-in date validation
- Valid dates but `start > end` → 400

## How I checked the numbers

- Had AI compute Q1 in a separate script, independent of the app; it matches (−$44,480.14)
- Unit tests for the key accounting rules, plus a Q1 golden test:
  - Drafts and voids excluded
  - Start and end dates included
  - Returns/discounts reduce revenue
  - Vendor credits reduce expenses
  - Entries on inactive accounts still count
  - Money stays exact (no floats)

## Where AI helped

- Used AI to break the task into smaller chunks:
  1. Scaffold: load `ledger.json` into typed objects
  2. Calculation + tests: build the income statement for a date range
  3. API + tests: `GET /income-statement` returning the statement as JSON
  4. Page: date pickers and the formatted statement table
  5. Docs: README and these notes
- Used AI to write the code, reviewing each piece before committing
- Used AI to explain Python and FastAPI code I was less familiar with (e.g. comprehensions, `Decimal.quantize`, `jsonable_encoder`), using C# equivalents
- Used AI as a sounding board; it surfaced edge-case scenarios in the ledger and I decided how to handle each, e.g.
  - Draft JE-019 dated in Q1: include or exclude?
  - JE-008 posted to inactive account 6300: report it?
  - Entries on 01-01 and 03-31: inclusive or exclusive range?
  - Returns/discounts in 4900: how they affect the revenue total
- Used AI to give me examples from the ledger to help me understand debits and credits:
  - What credits revenue? → JE-002, a sale (revenue up)
  - What debits revenue? → JE-012, a customer return (revenue down, via contra account 4900)
  - What debits an expense? → JE-006, payroll (expense up)
  - What credits an expense? → JE-020, a vendor refund for overbilling (expense down)

## Where I pushed back on AI

- JE-008 ($2,500.10 Coffee Expo booth) is posted to account 6300 Marketing (legacy), which is now marked inactive (`is_active: false`). AI said we couldn't tell whether the entry was posted before or after the account was deactivated. I argued that since the entry is `posted`, the account must have been active when it was posted, and that is the stronger reason to include it
- AI took `start`/`end` as plain strings and hand-parsed them, only so bad dates would return 400 with custom messages. That was reimplementing validation FastAPI already does, just to keep a status code we had picked ourselves. And since we control the frontend, whose date pickers always send valid `YYYY-MM-DD`, custom messages would only help someone hand-typing the URL. I asked to type them as dates instead: FastAPI rejects bad input with 422, the parsing code is gone, and the endpoint is 3 lines. Only `start > end` still needs a manual 400
- AI hand-wrote a 20-line `to_json` that copied every field of the statement into a dict. I asked why not use FastAPI's built-in serializer (`jsonable_encoder`). Checking it showed a trap: by default it turns `Decimal` into float (`9100.0`, `0`), which would break exact money. So it's one call with `custom_encoder={Decimal: money}`, sending every amount out as an exact `"0.00"` string; the API tests assert string amounts so a float would fail them

## What I would do next

- Draft preview toggle (e.g. `?include_drafts=true`), labeled as unapproved
- Validate ledger on load: every entry balances (debits = credits), every line references a known account
  - In production, the ledger system would most likely already enforce this upstream

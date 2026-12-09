# How each field is calculated

## Per-account amount (algorithm)
1. Start every account with `type` revenue or expense at 0 (asset/liability/equity excluded)
   - Zero-activity accounts still get listed
2. Go through each journal entry once; skip the whole entry if:
   - status is not `posted`
   - date is outside `start <= date <= end`
3. For each line in a kept entry:
   - Skip if the account `type` is not revenue or expense (the balance sheet side of the transaction)
   - Revenue account: add credit, subtract debit
   - Expense account: add debit, subtract credit
4. Each account's running total is its `amount` for the period

- Status/date filters are per **entry**; balance-sheet filter is per **line**

## Section `total`
- `sum(line amounts)` for accounts in that section
- Section is decided by account `subtype` (see map below), not `type`

## Account → section map

| Section | Subtype | Account | Type |
|---|---|---|---|
| Revenue | `operating_revenue` | 4000 Product Revenue | revenue |
| Revenue | `operating_revenue` | 4100 Subscription Revenue | revenue |
| Revenue | `contra_revenue` | 4900 Sales Returns & Discounts | revenue |
| Cost of goods sold | `cogs` | 5000 Cost of Goods Sold | expense |
| Operating expenses | `operating_expense` | 6000 Salaries | expense |
| Operating expenses | `operating_expense` | 6100 Rent | expense |
| Operating expenses | `operating_expense` | 6200 Software | expense |
| Operating expenses | `operating_expense` | 6300 Marketing (legacy), inactive | expense |
| Other income | `other_income` | 7000 Interest Income | revenue |
| _Not on statement_ | `balance_sheet` | 1000, 1100, 1200, 2000, 2100, 3000 | asset/liability/equity |

## Derived totals
- `gross_profit = revenue.total − cogs.total`
- `operating_income = gross_profit − operating_expenses.total`
- `net_income = operating_income + other_income.total`

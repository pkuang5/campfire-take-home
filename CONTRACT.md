# API contract

## `GET /income-statement?start=YYYY-MM-DD&end=YYYY-MM-DD`

**200 OK**

```jsonc
{
  "company": "string",
  "currency": "string",
  "start": "YYYY-MM-DD",
  "end": "YYYY-MM-DD",
  "sections": [              // always 4, in this order
    {
      "key": "revenue",      // revenue | cogs | operating_expenses | other_income
      "title": "Revenue",
      "lines": [             // every account in the section, even if 0.00
        { "account": "4000", "name": "Product Revenue", "amount": "0.00" }
      ],
      "total": "0.00"
    }
  ],
  "gross_profit": "0.00",       // revenue.total − cogs.total
  "operating_income": "0.00",   // gross_profit − operating_expenses.total
  "net_income": "0.00"          // operating_income + other_income.total
}
```

**422 Unprocessable Entity**: `start` or `end` is missing or not a valid `YYYY-MM-DD` date. FastAPI's standard validation error; `detail` lists the failing field.

**400 Bad Request**: `start > end`

```jsonc
{ "detail": "start date must be on or before end date" }
```

## Notes
- All amounts are decimal strings, 2 places, may be negative (e.g. `"-800.25"`)
- `start` / `end` echoed back
- How each field is calculated: [STATEMENT_LOGIC.md](STATEMENT_LOGIC.md)

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Dict, List

from app.ledger import Ledger

# (key, title, subtypes) in display order
SECTIONS = [
    ("revenue", "Revenue", ["operating_revenue", "contra_revenue"]),
    ("cogs", "Cost of goods sold", ["cogs"]),
    ("operating_expenses", "Operating expenses", ["operating_expense"]),
    ("other_income", "Other income", ["other_income"]),
]


@dataclass
class StatementLine:
    account: str
    name: str
    amount: Decimal


@dataclass
class Section:
    key: str
    title: str
    lines: List[StatementLine]
    total: Decimal


@dataclass
class IncomeStatement:
    company: str
    currency: str
    start: date
    end: date
    sections: List[Section]
    gross_profit: Decimal
    operating_income: Decimal
    net_income: Decimal


def build_statement(ledger: Ledger, start: date, end: date) -> IncomeStatement:
    # 1. Lookup from account number to account, since journal lines only store the number
    accounts = {a.number: a for a in ledger.accounts}

    # 2. Every income statement account starts at 0 so zero-activity accounts are still listed
    amounts: Dict[str, Decimal] = {
        a.number: Decimal("0") for a in ledger.accounts if a.type in ("revenue", "expense")
    }

    # 3. Add up each account's activity from posted entries in the date range
    #    Revenue: credit − debit; expense: debit − credit; balance sheet lines are skipped
    for entry in ledger.entries:
        if entry.status != "posted" or not (start <= entry.date <= end):
            continue
        for line in entry.lines:
            account = accounts[line.account]
            if account.type not in ("revenue", "expense"):
                continue
            if account.type == "revenue":
                amounts[line.account] += line.credit - line.debit
            else:
                amounts[line.account] += line.debit - line.credit

    # 4. Group accounts into sections by subtype and total each section
    #    e.g. Revenue = 4000 (35650.75) + 4100 (3000.00) + 4900 (-800.25) → total 37850.50
    sections = []
    for key, title, subtypes in SECTIONS:
        lines = [
            StatementLine(a.number, a.name, amounts[a.number])
            for a in ledger.accounts
            if a.subtype in subtypes
        ]
        sections.append(Section(key, title, lines, sum((l.amount for l in lines), Decimal("0"))))

    # 5. Subtotals between sections
    totals = {s.key: s.total for s in sections}
    gross_profit = totals["revenue"] - totals["cogs"]
    operating_income = gross_profit - totals["operating_expenses"]
    net_income = operating_income + totals["other_income"]

    # 6. Assemble the statement
    return IncomeStatement(
        company=ledger.company,
        currency=ledger.currency,
        start=start,
        end=end,
        sections=sections,
        gross_profit=gross_profit,
        operating_income=operating_income,
        net_income=net_income,
    )

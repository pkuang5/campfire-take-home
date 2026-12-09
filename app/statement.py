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
    accounts = {a.number: a for a in ledger.accounts}

    # Every income statement account starts at 0 so zero-activity accounts are still listed
    amounts: Dict[str, Decimal] = {
        a.number: Decimal("0") for a in ledger.accounts if a.type in ("revenue", "expense")
    }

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

    sections = []
    for key, title, subtypes in SECTIONS:
        lines = [
            StatementLine(a.number, a.name, amounts[a.number])
            for a in ledger.accounts
            if a.subtype in subtypes
        ]
        sections.append(Section(key, title, lines, sum((l.amount for l in lines), Decimal("0"))))

    totals = {s.key: s.total for s in sections}
    gross_profit = totals["revenue"] - totals["cogs"]
    operating_income = gross_profit - totals["operating_expenses"]
    net_income = operating_income + totals["other_income"]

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

import json
from datetime import date
from decimal import Decimal

from app.ledger import LEDGER_PATH, load_ledger, parse_ledger
from app.statement import build_statement

with open(LEDGER_PATH, encoding="utf-8") as f:
    ACCOUNTS = json.load(f)["accounts"]

INCOME_STATEMENT_ACCOUNTS = ["4000", "4100", "4900", "5000", "6000", "6100", "6200", "6300", "7000"]


def je(day, debit_account, credit_account, amount, status="posted"):
    return {
        "id": "JE", "date": day, "status": status, "memo": "",
        "lines": [
            {"account": debit_account, "debit": amount, "credit": "0.00"},
            {"account": credit_account, "debit": "0.00", "credit": amount},
        ],
    }


def make_ledger(*entries):
    return parse_ledger({"company": "Test Co", "currency": "USD", "accounts": ACCOUNTS, "journal_entries": list(entries)})


def statement(*entries, start="2026-01-01", end="2026-12-31"):
    return build_statement(make_ledger(*entries), date.fromisoformat(start), date.fromisoformat(end))


def amount(stmt, account):
    return next(l.amount for s in stmt.sections for l in s.lines if l.account == account)


def total(stmt, key):
    return next(s.total for s in stmt.sections if s.key == key)


def test_only_posted_entries_count():
    stmt = statement(
        je("2026-01-10", "1100", "4000", "100.00"),
        je("2026-01-10", "1100", "4000", "200.00", status="draft"),
        je("2026-01-10", "1100", "4000", "400.00", status="void"),
    )
    assert amount(stmt, "4000") == Decimal("100.00")


def test_date_range_is_inclusive_on_both_ends():
    stmt = statement(
        je("2026-01-31", "1100", "4000", "1.00"),
        je("2026-02-01", "1100", "4000", "10.00"),
        je("2026-02-28", "1100", "4000", "100.00"),
        je("2026-03-01", "1100", "4000", "1000.00"),
        start="2026-02-01", end="2026-02-28",
    )
    assert amount(stmt, "4000") == Decimal("110.00")


def test_single_day_range():
    stmt = statement(
        je("2026-03-31", "1000", "7000", "42.18"),
        je("2026-04-01", "1000", "7000", "1.00"),
        start="2026-03-31", end="2026-03-31",
    )
    assert amount(stmt, "7000") == Decimal("42.18")


def test_revenue_credit_is_positive():
    stmt = statement(je("2026-01-10", "1100", "4000", "500.00"))
    assert amount(stmt, "4000") == Decimal("500.00")
    assert total(stmt, "revenue") == Decimal("500.00")


def test_contra_revenue_reduces_revenue():
    stmt = statement(
        je("2026-01-10", "1100", "4000", "1000.00"),
        je("2026-01-11", "4900", "1100", "150.00"),
    )
    assert amount(stmt, "4900") == Decimal("-150.00")
    assert total(stmt, "revenue") == Decimal("850.00")


def test_expense_credit_reduces_expense():
    stmt = statement(
        je("2026-03-10", "6200", "2000", "1199.97"),
        je("2026-03-20", "2000", "6200", "100.00"),
    )
    assert amount(stmt, "6200") == Decimal("1099.97")


def test_inactive_account_is_still_reported():
    stmt = statement(je("2026-01-20", "6300", "2000", "2500.10"))
    assert amount(stmt, "6300") == Decimal("2500.10")
    assert total(stmt, "operating_expenses") == Decimal("2500.10")


def test_balance_sheet_accounts_never_appear():
    stmt = statement(je("2026-01-10", "1100", "2100", "12000.00"))
    accounts = [l.account for s in stmt.sections for l in s.lines]
    assert accounts == INCOME_STATEMENT_ACCOUNTS
    assert stmt.net_income == 0


def test_no_activity_lists_every_account_at_zero():
    stmt = statement()
    assert [s.key for s in stmt.sections] == ["revenue", "cogs", "operating_expenses", "other_income"]
    assert [l.account for s in stmt.sections for l in s.lines] == INCOME_STATEMENT_ACCOUNTS
    assert all(l.amount == 0 for s in stmt.sections for l in s.lines)
    assert all(s.total == 0 for s in stmt.sections)
    assert stmt.gross_profit == stmt.operating_income == stmt.net_income == 0


def test_subtotals_follow_formulas():
    stmt = statement(
        je("2026-01-10", "1100", "4000", "1000.00"),
        je("2026-01-10", "5000", "1200", "400.00"),
        je("2026-01-10", "6100", "1000", "300.00"),
        je("2026-01-10", "1000", "7000", "50.00"),
    )
    assert stmt.gross_profit == Decimal("600.00")
    assert stmt.operating_income == Decimal("300.00")
    assert stmt.net_income == Decimal("350.00")


def test_money_is_exact():
    stmt = statement(
        je("2026-01-10", "1100", "4000", "0.10"),
        je("2026-01-10", "1100", "4000", "0.20"),
    )
    assert amount(stmt, "4000") == Decimal("0.30")


def test_q1_2026_golden():
    stmt = build_statement(load_ledger(), date(2026, 1, 1), date(2026, 3, 31))

    expected_lines = {
        "4000": "35650.75",   # JE-002 + JE-010 + JE-016 (JE-009 void, JE-001/JE-024 out of range)
        "4100": "3000.00",    # JE-005 + JE-014 + JE-021
        "4900": "-800.25",    # JE-012 return + JE-016 discount
        "5000": "14272.75",   # JE-003 + JE-011 + JE-017
        "6000": "55500.00",   # 3 x payroll (JE-019 draft excluded)
        "6100": "9000.00",    # JE-007 on 01-01
        "6200": "1099.97",    # JE-018 less JE-020 vendor credit
        "6300": "2500.10",    # JE-008, inactive account
        "7000": "42.18",      # JE-023 on 03-31
    }
    for account, expected in expected_lines.items():
        assert amount(stmt, account) == Decimal(expected), account

    assert total(stmt, "revenue") == Decimal("37850.50")
    assert total(stmt, "cogs") == Decimal("14272.75")
    assert total(stmt, "operating_expenses") == Decimal("68100.07")
    assert total(stmt, "other_income") == Decimal("42.18")
    assert stmt.gross_profit == Decimal("23577.75")
    assert stmt.operating_income == Decimal("-44522.32")
    assert stmt.net_income == Decimal("-44480.14")

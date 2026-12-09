import json
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import List

LEDGER_PATH = Path(__file__).resolve().parent.parent / "ledger.json"


@dataclass
class Account:
    number: str
    name: str
    type: str
    subtype: str
    is_active: bool


@dataclass
class Line:
    account: str
    debit: Decimal
    credit: Decimal


@dataclass
class JournalEntry:
    id: str
    date: date
    status: str
    memo: str
    lines: List[Line]


@dataclass
class Ledger:
    company: str
    currency: str
    accounts: List[Account]
    entries: List[JournalEntry]


def parse_ledger(data: dict) -> Ledger:
    accounts = [Account(**a) for a in data["accounts"]]
    entries = [
        JournalEntry(
            id=e["id"],
            date=date.fromisoformat(e["date"]),
            status=e["status"],
            memo=e["memo"],
            lines=[
                Line(account=l["account"], debit=Decimal(l["debit"]), credit=Decimal(l["credit"]))
                for l in e["lines"]
            ],
        )
        for e in data["journal_entries"]
    ]
    return Ledger(data["company"], data["currency"], accounts, entries)


def load_ledger(path: Path = LEDGER_PATH) -> Ledger:
    with open(path, encoding="utf-8") as f:
        return parse_ledger(json.load(f))

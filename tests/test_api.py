import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_q1_returns_statement_with_string_amounts():
    r = client.get("/income-statement", params={"start": "2026-01-01", "end": "2026-03-31"})
    assert r.status_code == 200
    body = r.json()
    assert body["start"] == "2026-01-01"
    assert body["end"] == "2026-03-31"
    assert [s["key"] for s in body["sections"]] == ["revenue", "cogs", "operating_expenses", "other_income"]
    revenue = body["sections"][0]
    assert revenue["lines"][2] == {"account": "4900", "name": "Sales Returns & Discounts", "amount": "-800.25"}
    assert revenue["total"] == "37850.50"
    assert body["net_income"] == "-44480.14"


def test_zero_amounts_have_two_decimals():
    r = client.get("/income-statement", params={"start": "2026-04-01", "end": "2026-04-30"})
    assert r.status_code == 200
    cogs = r.json()["sections"][1]
    assert cogs["lines"][0]["amount"] == "0.00"
    assert cogs["total"] == "0.00"


@pytest.mark.parametrize("params", [
    {},
    {"start": "2026-01-01"},
    {"start": "01/01/2026", "end": "2026-03-31"},
    {"start": "2026-01-01", "end": "2026-02-30"},
])
def test_missing_or_malformed_date_returns_422(params):
    r = client.get("/income-statement", params=params)
    assert r.status_code == 422


def test_start_after_end_returns_400():
    r = client.get("/income-statement", params={"start": "2026-03-31", "end": "2026-01-01"})
    assert r.status_code == 400
    assert r.json() == {"detail": "start date must be on or before end date"}

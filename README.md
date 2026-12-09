# Income statement

Income statement (P&L) for Northwind Coffee Roasters over any date range, from `ledger.json`.

- Backend: Python + FastAPI, `GET /income-statement?start=YYYY-MM-DD&end=YYYY-MM-DD`
- Frontend: one HTML page served by the same app at `/`
- Decisions, assumptions, and Q1 2026 net income: [NOTES.md](NOTES.md)
- Video walkthrough: [walkthrough.mp4](walkthrough.mp4)

## Versions

- Python 3.9.5
- FastAPI 0.115.6, uvicorn 0.32.1, pytest 8.3.4, httpx 0.28.1 (pinned in `requirements.txt`)

## Setup (Mac)

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the backend and frontend

```
uvicorn app.main:app --reload
```

- Page: http://127.0.0.1:8000/
- API: http://127.0.0.1:8000/income-statement?start=2026-01-01&end=2026-03-31
- API docs: http://127.0.0.1:8000/docs

## Run the tests

```
python -m pytest
```

## Layout

| File | What it does |
| --- | --- |
| `app/ledger.py` | Loads `ledger.json` into dataclasses (`Decimal` money, real dates) |
| `app/statement.py` | `build_statement(ledger, start, end)`: all the accounting |
| `app/main.py` | FastAPI routes: the JSON endpoint and the page |
| `app/static/index.html` | Date pickers and the statement table |
| `tests/test_statement.py` | Accounting rules and the Q1 golden numbers |
| `tests/test_api.py` | Response format and bad input |
| `STATEMENT_LOGIC.md` | How each number is calculated |
| `CONTRACT.md` | API response shape |

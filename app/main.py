from datetime import date
from decimal import Decimal
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.responses import FileResponse

from app.ledger import load_ledger
from app.statement import build_statement

app = FastAPI(title="Income statement")
LEDGER = load_ledger()
INDEX_HTML = Path(__file__).parent / "static" / "index.html"


def money(amount: Decimal) -> str:
    return str(amount.quantize(Decimal("0.01")))


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(INDEX_HTML)


# Missing or malformed dates are rejected by FastAPI with 422 before this runs
@app.get("/income-statement")
def income_statement(start: date, end: date):
    if start > end:
        raise HTTPException(400, "start date must be on or before end date")
    # Default encoder turns Decimal into float; send money as exact "0.00" strings instead
    return jsonable_encoder(build_statement(LEDGER, start, end), custom_encoder={Decimal: money})

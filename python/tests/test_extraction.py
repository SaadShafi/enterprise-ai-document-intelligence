from datetime import date

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from docai.adapters.api.app import create_app
from docai.config import Settings
from docai.extraction import validators as v
from docai.extraction.extractor import Extractor, redact
from docai.extraction.tokens import Token, tokens_from_text

TOKEN = "d" * 40

CHEQUE = """BANK OF EXAMPLE              Cheque No: 004512
Date: 15-01-2026
Pay: Ayesha Khan
Rupees: Twenty Five Thousand Five Hundred only
Amount: Rs. 25,500/-
IBAN: PK36SCBL0000001123456702"""

CNIC = """Name: Muhammad Ali
Father Name: Ahmed Ali
Identity Number: 42101-1234567-1
Date of Birth: 01.02.1990
Date of Expiry: 01.02.2030"""


def fields(doc_type: str, text: str) -> dict[str, object]:
    return {f.name: f for f in Extractor().extract(doc_type, tokens_from_text(text))}


def test_validators() -> None:
    assert v.normalise_cnic("4210112345671") == "42101-1234567-1"
    assert v.normalise_cnic("123") is None
    assert v.valid_iban("PK36SCBL0000001123456702")
    assert not v.valid_iban("PK36SCBL0000001123456703")
    assert not v.valid_iban("not an iban")
    assert v.parse_amount("Rs. 25,500/-") == 25_500
    assert v.parse_amount("abc") is None
    assert v.parse_amount("-5") is None
    assert v.parse_date("15/01/2026") == date(2026, 1, 15)
    assert v.parse_date("yesterday") is None
    assert v.words_to_number("Twenty Five Thousand Five Hundred only") == 25_500
    assert v.words_to_number("Two Lakh Fifty Thousand") == 250_000
    assert v.words_to_number("one crore") == 10_000_000
    assert v.words_to_number("banana") is None
    assert v.words_to_number("only") is None


def test_cheque_extraction_and_cross_check() -> None:
    f = fields("cheque", CHEQUE)
    assert f["payee"].value == "Ayesha Khan"
    assert f["amount"].value == "25500.00"
    assert f["date"].value == "2026-01-15"
    assert f["iban"].valid
    assert f["cheque_number"].value == "004512"
    assert not f["amount"].needs_review


def test_amount_mismatch_routes_to_review() -> None:
    f = fields("cheque", CHEQUE.replace("Rs. 25,500/-", "Rs. 52,500/-"))
    assert f["amount"].needs_review and not f["amount"].valid


def test_cnic_extraction() -> None:
    f = fields("cnic", CNIC)
    assert f["identity_number"].value == "42101-1234567-1"
    assert f["father_name"].value == "Ahmed Ali"
    assert f["date_of_birth"].value == "1990-02-01"


def test_value_below_label_and_low_ocr_confidence() -> None:
    tokens = [
        Token("Total", 10, 10, 50, 20),
        Token("1,250.00", 10, 30, 80, 40, confidence=0.6),
    ]
    total = {f.name: f for f in Extractor().extract("invoice", tokens)}["total"]
    assert total.value == "1250.00"
    assert total.needs_review


def test_missing_fields_and_unknown_type() -> None:
    f = fields("invoice", "nothing useful here")
    assert all(x.needs_review and x.value is None for x in f.values())
    with pytest.raises(ValueError):
        Extractor().extract("passport", [])


def test_redaction() -> None:
    assert redact("42101-1234567-1") == "*****-****567-1"
    assert redact("abc") == "***"
    assert redact(None) is None


def test_api_redacts_sensitive_fields() -> None:
    client = TestClient(create_app(Settings(environment="test", service_token=SecretStr(TOKEN))))
    h = {"X-Service-Token": TOKEN}
    body = client.post(
        "/v1/documents/extract", json={"doc_type": "cnic", "text": CNIC}, headers=h
    ).json()
    cnic = next(f for f in body["fields"] if f["name"] == "identity_number")
    assert cnic["value"].startswith("*****")
    tokens = [
        {"text": "Total", "x0": 0, "y0": 0, "x1": 30, "y1": 10},
        {"text": "99.50", "x0": 40, "y0": 0, "x1": 70, "y1": 10},
    ]
    inv = client.post(
        "/v1/documents/extract", json={"doc_type": "invoice", "tokens": tokens}, headers=h
    )
    assert any(f["value"] == "99.50" for f in inv.json()["fields"])
    both = client.post(
        "/v1/documents/extract", json={"doc_type": "cnic", "text": "x", "tokens": tokens}, headers=h
    )
    assert both.status_code == 422

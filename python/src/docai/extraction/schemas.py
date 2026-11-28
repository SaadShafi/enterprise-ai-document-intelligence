"""Document types: which fields to look for, their label synonyms and validators."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from docai.extraction import validators as v


@dataclass(frozen=True)
class FieldSpec:
    name: str
    labels: tuple[str, ...]
    normalise: Callable[[str], str | None]
    sensitive: bool = False


def _text(value: str) -> str | None:
    value = value.strip(" :")
    return value or None


def _amount(value: str) -> str | None:
    amount = v.parse_amount(value)
    return f"{amount:.2f}" if amount is not None else None


def _date(value: str) -> str | None:
    parsed = v.parse_date(value)
    return parsed.isoformat() if parsed else None


def _iban(value: str) -> str | None:
    compact = value.replace(" ", "").upper()
    return compact if v.valid_iban(compact) else None


SCHEMAS: dict[str, tuple[FieldSpec, ...]] = {
    "cheque": (
        FieldSpec("payee", ("pay", "pay to", "payee"), _text),
        FieldSpec("amount", ("amount", "rs", "pkr"), _amount),
        FieldSpec("amount_in_words", ("rupees", "amount in words", "sum of"), _text),
        FieldSpec("date", ("date", "dated"), _date),
        FieldSpec("iban", ("iban", "account", "a/c"), _iban, sensitive=True),
        FieldSpec("cheque_number", ("cheque no", "cheque number", "chq no"), _text),
    ),
    "cnic": (
        FieldSpec("name", ("name",), _text),
        FieldSpec("father_name", ("father name", "husband name"), _text),
        FieldSpec(
            "identity_number",
            ("identity number", "cnic", "cnic no"),
            v.normalise_cnic,
            sensitive=True,
        ),
        FieldSpec("date_of_birth", ("date of birth", "dob"), _date),
        FieldSpec("date_of_expiry", ("date of expiry", "expiry"), _date),
    ),
    "invoice": (
        FieldSpec("invoice_number", ("invoice no", "invoice number", "invoice #"), _text),
        FieldSpec("invoice_date", ("invoice date", "date"), _date),
        FieldSpec("vendor", ("vendor", "seller", "from"), _text),
        FieldSpec("ntn", ("ntn", "tax number"), _text),
        FieldSpec("total", ("total", "amount due", "grand total"), _amount),
    ),
}

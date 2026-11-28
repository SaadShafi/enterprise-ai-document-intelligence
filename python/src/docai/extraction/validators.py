"""Field validators and normalisers."""

from __future__ import annotations

import re
from datetime import date, datetime

CNIC_RE = re.compile(r"^\d{5}-\d{7}-\d$")
DATE_FORMATS = ("%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d", "%d.%m.%Y", "%d %b %Y", "%d %B %Y")

_UNITS = {
    w: i
    for i, w in enumerate(
        [
            "zero",
            "one",
            "two",
            "three",
            "four",
            "five",
            "six",
            "seven",
            "eight",
            "nine",
            "ten",
            "eleven",
            "twelve",
            "thirteen",
            "fourteen",
            "fifteen",
            "sixteen",
            "seventeen",
            "eighteen",
            "nineteen",
        ]
    )
}
_TENS = {
    w: 10 * (i + 2)
    for i, w in enumerate(
        ["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
    )
}
_SCALES = {
    "hundred": 100,
    "thousand": 1_000,
    "lakh": 100_000,
    "lac": 100_000,
    "million": 1_000_000,
    "crore": 10_000_000,
}


def normalise_cnic(value: str) -> str | None:
    digits = re.sub(r"\D", "", value)
    if len(digits) != 13:
        return None
    formatted = f"{digits[:5]}-{digits[5:12]}-{digits[12]}"
    return formatted if CNIC_RE.match(formatted) else None


def valid_iban(value: str) -> bool:
    """ISO 13616 mod-97 check (works for any country, e.g. PK36SCBL0000001123456702)."""
    iban = re.sub(r"\s", "", value).upper()
    if not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{10,30}", iban):
        return False
    rearranged = iban[4:] + iban[:4]
    numeric = "".join(str(int(ch, 36)) for ch in rearranged)
    return int(numeric) % 97 == 1


def parse_amount(value: str) -> float | None:
    cleaned = re.sub(r"(?i)(rs\.?|pkr|usd|\$|/-|,)", "", value).strip()
    try:
        amount = float(cleaned)
    except ValueError:
        return None
    return amount if amount >= 0 else None


def parse_date(value: str) -> date | None:
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(value.strip(), fmt).date()
        except ValueError:
            continue
    return None


def words_to_number(text: str) -> int | None:
    """'Twenty Five Thousand Five Hundred only' -> 25500 (supports lakh/crore)."""
    words = re.sub(r"[^a-z ]", " ", text.lower()).split()
    words = [w for w in words if w not in {"and", "only", "rupees", "rs", "pkr", "dollars"}]
    if not words:
        return None
    total, current = 0, 0
    for word in words:
        if word in _UNITS:
            current += _UNITS[word]
        elif word in _TENS:
            current += _TENS[word]
        elif word == "hundred":
            current = max(current, 1) * 100
        elif word in _SCALES:
            total += max(current, 1) * _SCALES[word]
            current = 0
        else:
            return None
    return total + current

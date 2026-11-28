"""Layout-aware extraction: find a label, read the value to its right or below it."""

from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher

from docai.extraction.schemas import SCHEMAS, FieldSpec
from docai.extraction.tokens import Token
from docai.extraction.validators import parse_amount, words_to_number


@dataclass(frozen=True)
class ExtractedField:
    name: str
    raw: str | None
    value: str | None
    confidence: float
    valid: bool
    needs_review: bool
    sensitive: bool


def _lines(tokens: list[Token]) -> list[list[Token]]:
    """Group tokens into visual lines by vertical overlap, left to right."""
    lines: list[list[Token]] = []
    for tok in sorted(tokens, key=lambda t: (t.y_mid, t.x0)):
        if lines and abs(lines[-1][0].y_mid - tok.y_mid) < 0.6 * tok.height:
            lines[-1].append(tok)
        else:
            lines.append([tok])
    return [sorted(line, key=lambda t: t.x0) for line in lines]


def _similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower().strip(":#. "), b.lower().strip(":#. ")).ratio()


def _find_label(
    lines: list[list[Token]], labels: tuple[str, ...]
) -> tuple[int, int, int, float] | None:
    """Return (line index, first token, token after label, match score) of the best label."""
    best: tuple[int, int, int, float] | None = None
    for li, line in enumerate(lines):
        for start in range(len(line)):
            for label in labels:
                n = len(label.split())
                if start + n > len(line):
                    continue
                candidate = " ".join(t.text for t in line[start : start + n])
                score = _similarity(candidate, label)
                if score >= 0.8 and (best is None or score > best[3]):
                    best = (li, start, start + n, score)
    return best


def _value_tokens(lines: list[list[Token]], li: int, end: int) -> list[Token]:
    same_line = lines[li][end:]
    if same_line:
        return same_line
    if li + 1 < len(lines):
        label_x = lines[li][0].x0
        return [t for t in lines[li + 1] if t.x1 >= label_x]
    return []


class Extractor:
    def __init__(self, review_threshold: float = 0.8) -> None:
        self.review_threshold = review_threshold

    def extract(self, doc_type: str, tokens: list[Token]) -> list[ExtractedField]:
        if doc_type not in SCHEMAS:
            raise ValueError(f"unsupported document type: {doc_type}")
        lines = _lines(tokens)
        fields = [self._extract_field(spec, lines) for spec in SCHEMAS[doc_type]]
        if doc_type == "cheque":
            fields = _cross_check_amount(fields)
        return fields

    def _extract_field(self, spec: FieldSpec, lines: list[list[Token]]) -> ExtractedField:
        found = _find_label(lines, spec.labels)
        if found is None:
            return ExtractedField(spec.name, None, None, 0.0, False, True, spec.sensitive)
        li, _, end, label_score = found
        value_tokens = _value_tokens(lines, li, end)
        raw = " ".join(t.text for t in value_tokens).strip(" :") or None
        value = spec.normalise(raw) if raw else None
        ocr_conf = min((t.confidence for t in value_tokens), default=0.0)
        valid = value is not None
        confidence = round(ocr_conf * label_score * (1.0 if valid else 0.4), 4)
        return ExtractedField(
            spec.name,
            raw,
            value,
            confidence,
            valid,
            confidence < self.review_threshold,
            spec.sensitive,
        )


def _cross_check_amount(fields: list[ExtractedField]) -> list[ExtractedField]:
    by_name = {f.name: f for f in fields}
    figures, words = by_name.get("amount"), by_name.get("amount_in_words")
    if not (figures and words and figures.value and words.raw):
        return fields
    in_words = words_to_number(words.raw)
    amount = parse_amount(figures.value)
    if in_words is None or amount is None or abs(in_words - amount) > 0.5:
        return [
            ExtractedField(f.name, f.raw, f.value, f.confidence, False, True, f.sensitive)
            if f.name in {"amount", "amount_in_words"}
            else f
            for f in fields
        ]
    return fields


def redact(value: str | None) -> str | None:
    if value is None:
        return None
    keep = 4
    chars = [c for c in value if c.isalnum()]
    if len(chars) <= keep:
        return "*" * len(value)
    hidden = len(chars) - keep
    out = []
    for c in value:
        if c.isalnum() and hidden > 0:
            out.append("*")
            hidden -= 1
        else:
            out.append(c)
    return "".join(out)

"""Document extraction endpoint."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field, model_validator

from docai.extraction.extractor import Extractor, redact
from docai.extraction.tokens import Token, tokens_from_text


class TokenIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(min_length=1, max_length=200)
    x0: float
    y0: float
    x1: float
    y1: float
    confidence: float = Field(default=1.0, ge=0, le=1)


class ExtractIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    doc_type: Literal["cheque", "cnic", "invoice"]
    tokens: list[TokenIn] | None = Field(default=None, max_length=5_000)
    text: str | None = Field(default=None, max_length=20_000)
    redacted: bool = True

    @model_validator(mode="after")
    def one_source(self) -> ExtractIn:
        if (self.tokens is None) == (self.text is None):
            raise ValueError("provide exactly one of 'tokens' or 'text'")
        return self


class FieldOut(BaseModel):
    name: str
    value: str | None
    confidence: float
    valid: bool
    needs_review: bool


class ExtractOut(BaseModel):
    doc_type: str
    fields: list[FieldOut]
    needs_review: bool


def build_router() -> APIRouter:
    router = APIRouter(prefix="/v1/documents")
    extractor = Extractor()

    @router.post("/extract", response_model=ExtractOut)
    def extract(body: ExtractIn) -> ExtractOut:
        if body.tokens is not None:
            tokens = [Token(**t.model_dump()) for t in body.tokens]
        else:
            tokens = tokens_from_text(body.text or "")
        try:
            fields = extractor.extract(body.doc_type, tokens)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        out = [
            FieldOut(
                name=f.name,
                value=redact(f.value) if (f.sensitive and body.redacted) else f.value,
                confidence=f.confidence,
                valid=f.valid,
                needs_review=f.needs_review,
            )
            for f in fields
        ]
        return ExtractOut(
            doc_type=body.doc_type, fields=out, needs_review=any(f.needs_review for f in fields)
        )

    return router

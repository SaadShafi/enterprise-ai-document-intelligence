"""OCR tokens and the port any OCR engine adapter implements."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class Token:
    text: str
    x0: float
    y0: float
    x1: float
    y1: float
    confidence: float = 1.0

    @property
    def y_mid(self) -> float:
        return (self.y0 + self.y1) / 2

    @property
    def height(self) -> float:
        return max(self.y1 - self.y0, 1e-6)


class OcrPort(Protocol):
    def read(self, document: bytes) -> list[Token]: ...


def tokens_from_text(text: str, char_width: float = 7.0, line_height: float = 20.0) -> list[Token]:
    """Adapter for digital documents: lay plain text out as positioned word tokens."""
    tokens: list[Token] = []
    for line_no, line in enumerate(text.splitlines()):
        col = 0
        for word in line.split(" "):
            if word:
                x0 = col * char_width
                tokens.append(
                    Token(
                        word,
                        x0,
                        line_no * line_height,
                        x0 + len(word) * char_width,
                        line_no * line_height + line_height * 0.8,
                    )
                )
            col += len(word) + 1
    return tokens

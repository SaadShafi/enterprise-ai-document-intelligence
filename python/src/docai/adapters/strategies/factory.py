"""Chooses the model strategy served by /v1/predict."""

from docai.adapters.strategies.baseline import BaselineStrategy
from docai.domain.ports import ModelStrategy


def build_strategy() -> ModelStrategy:
    return BaselineStrategy()

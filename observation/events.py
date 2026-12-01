"""Событие изменения остатка (неизменяемый снимок)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class StockLevelChangedEvent:
    """Событие FR-11: в ячейке изменился остаток."""

    location_code: str
    new_qty: float

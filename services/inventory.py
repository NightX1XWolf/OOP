"""Лист инвентаризации и Итератор обхода ячеек (FR-08, FR-09)."""
from abc import ABC, abstractmethod


class IIterator(ABC):
    @abstractmethod
    def has_next(self) -> bool:
        ...

    @abstractmethod
    def next(self):
        ...


class CellIterator(IIterator):
    """Последовательный обход ячеек листа без раскрытия внутреннего представления."""

    def __init__(self, cells: list):
        self._cells = list(cells)
        self._pos = 0

    def has_next(self) -> bool:
        return self._pos < len(self._cells)

    def next(self):
        cell = self._cells[self._pos]
        self._pos += 1
        return cell


class InventorySheet:
    """Задание на проверку сектора: список ячеек."""

    def __init__(self, sheet_number: str):
        self._sheet_number = sheet_number
        self._cells: list = []

    @property
    def sheet_number(self) -> str:
        return self._sheet_number

    @property
    def cells(self) -> list:
        return list(self._cells)

    def add_cell(self, location) -> None:
        self._cells.append(location)

    def create_iterator(self) -> IIterator:
        return CellIterator(self._cells)

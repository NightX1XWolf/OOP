"""Ячейка хранения: стеллаж-полка-ярус."""


class Location:
    """Физическая ячейка склада с признаком занятости."""

    def __init__(self, aisle: str, shelf: str, tier: int):
        self._aisle = aisle
        self._shelf = shelf
        self._tier = tier
        self._is_free = True
        self._code = f"{aisle}-{shelf}-{tier}"

    @property
    def code(self) -> str:
        return self._code

    @property
    def aisle(self) -> str:
        return self._aisle

    @property
    def is_free(self) -> bool:
        return self._is_free

    def occupy(self) -> None:
        """Предусловие: ячейка свободна. Постусловие: занята."""
        if not self._is_free:
            raise ValueError(f"Ячейка {self._code} уже занята")
        self._is_free = False

    def release(self) -> None:
        """Предусловие: ячейка занята. Постусловие: свободна."""
        if self._is_free:
            raise ValueError(f"Ячейка {self._code} уже свободна")
        self._is_free = True

    def __repr__(self) -> str:
        return f"Location({self._code!r}, free={self._is_free})"

"""Товарная позиция — справочник номенклатуры."""


class ProductItem:
    """Наименование товара с точкой заказа (FR-11)."""

    def __init__(self, sku: str, name: str, unit: str = "шт", min_level: float = 0.0):
        self._sku = sku
        self._name = name
        self._unit = unit
        self._min_level = min_level

    @property
    def sku(self) -> str:
        return self._sku

    @property
    def name(self) -> str:
        return self._name

    @property
    def unit(self) -> str:
        return self._unit

    @property
    def min_level(self) -> float:
        return self._min_level

    def __repr__(self) -> str:
        return f"ProductItem({self._sku!r}, {self._name!r})"

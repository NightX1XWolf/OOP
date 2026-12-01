"""Склад — реестр ячеек и поиск свободных."""


class Warehouse:
    """Контейнер ячеек; знает геометрию, поэтому ищет ближайшую свободную."""

    def __init__(self, name: str):
        self._name = name
        self._locations = []

    @property
    def name(self) -> str:
        return self._name

    def register_location(self, location) -> None:
        self._locations.append(location)

    def find_location(self, code: str):
        for loc in self._locations:
            if loc.code == code:
                return loc
        raise KeyError(f"Ячейка {code} не найдена")

    def free_locations(self) -> list:
        return [loc for loc in self._locations if loc.is_free]

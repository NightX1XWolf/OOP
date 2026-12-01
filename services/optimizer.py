"""Оптимизация маршрута обхода ячеек (FR-16)."""


class RouteOptimizer:
    """Жадная сортировка по секторам: ближайший сосед в упрощённой модели."""

    def generate_path(self, cells: list) -> list:
        return sorted(cells, key=lambda c: (c.aisle, c.code))

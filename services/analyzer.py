"""ABC/XYZ-анализ оборачиваемости (FR-20)."""


class ABC_XYZ_Analyzer:
    """Группировка товаров по прибыльности (ABC) и стабильности спроса (XYZ)."""

    def calculate_matrix(self, items: dict) -> dict:
        """items: {ProductItem: [месячные продажи]}; возвращает {sku: (ABC, XYZ)}."""
        revenues = {item.sku: sum(sales) for item, sales in items.items()}
        sorted_skus = sorted(revenues, key=lambda s: revenues[s], reverse=True)
        matrix = {}
        n = len(sorted_skus)
        for idx, sku in enumerate(sorted_skus):
            abc = "A" if idx < n * 0.2 else ("B" if idx < n * 0.5 else "C")
            sales = list(items[[i for i in items if i.sku == sku][0]])
            mean = sum(sales) / len(sales) if sales else 0
            variance = sum((x - mean) ** 2 for x in sales) / len(sales) if sales else 0
            cv = (variance ** 0.5 / mean) if mean else 0
            xyz = "X" if cv < 0.15 else ("Y" if cv < 0.5 else "Z")
            matrix[sku] = (abc, xyz)
        return matrix

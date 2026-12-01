"""Приходная накладная (FR-01, FR-02, FR-03)."""
from documents.document import Document


class GoodsReceiptNote(Document):
    """При проведении создаёт партии и размещает их в свободных ячейках."""

    def __init__(self, doc_number: str, author_id: int, warehouse, stock_subject=None):
        super().__init__(doc_number, author_id)
        self._warehouse = warehouse
        self._stock_subject = stock_subject
        self.created_batches: list = []

    def validate(self) -> bool:
        return len(self._lines) > 0

    def _apply(self) -> None:
        for line in self._lines:
            free = self._warehouse.free_locations()
            if not free:
                raise RuntimeError("Нет свободных ячеек для размещения")
            batch = BatchForReceipt = _make_batch(line, self._stock_subject)
            batch.accept()
            batch.place_to_location(free[0])
            self.created_batches.append(batch)


def _make_batch(line, stock_subject):
    from model.batch import Batch
    return Batch(line.product, line.quantity, stock_subject)

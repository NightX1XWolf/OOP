"""Акт списания (FR-10, FR-13)."""
from documents.document import Document


class WriteOffAct(Document):
    """Списание по результатам инвентаризации; основание для цепочки — отмена запрещена."""

    def __init__(self, doc_number: str, author_id: int, batches: list, inventory_sheet=None):
        super().__init__(doc_number, author_id)
        self._batches = list(batches)
        self._inventory_sheet = inventory_sheet

    def validate(self) -> bool:
        return len(self._batches) > 0 and self._inventory_sheet is not None

    def _is_basis_for_chain(self) -> bool:
        return True

    def _apply(self) -> None:
        for batch in self._batches:
            batch.write_off("расхождение инвентаризации")

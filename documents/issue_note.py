"""Расходная накладная (FR-06, FR-07, FR-05)."""
from documents.document import Document
from model.batch_states import ReservedState


class GoodsIssueNote(Document):
    """При проведении отгружает зарезервированные партии."""

    def __init__(self, doc_number: str, author_id: int, batches: list):
        super().__init__(doc_number, author_id)
        self._reserved_batches = list(batches)

    def validate(self) -> bool:
        if not self._reserved_batches:
            return False
        for batch in self._reserved_batches:
            if not isinstance(batch.state, ReservedState):
                return False
            if batch.state.author_id != self._author_id:
                return False
        return True

    def _apply(self) -> None:
        for batch in self._reserved_batches:
            batch.ship(self._author_id)

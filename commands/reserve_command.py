"""Команда резервирования партии под заказ (FR-04)."""
from commands.command import ICommand


class ReserveBatchCommand(ICommand):
    """Резервирование с возможностью отката через release()."""

    def __init__(self, batch, order_ref: str, author_id: int):
        self._batch = batch
        self._order_ref = order_ref
        self._author_id = author_id

    @property
    def name(self) -> str:
        return f"Резерв {self._batch.serial_number} -> {self._order_ref}"

    def execute(self) -> None:
        self._batch.reserve(self._order_ref, self._author_id)

    def undo(self) -> None:
        self._batch.release()

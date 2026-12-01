"""Партия товара — центральный класс предметной области."""
from model.batch_states import DraftState


class Batch:
    """Партия с объектом-состоянием вместо поля-статуса (паттерн Состояние)."""

    _next_serial = 1

    def __init__(self, product, quantity: float, stock_subject=None):
        self._serial_number = f"SN-{Batch._next_serial:06d}"
        Batch._next_serial += 1
        self._product = product
        self._quantity = quantity
        self._location = None
        self._stock_subject = stock_subject
        self._state = DraftState(self)

    @property
    def serial_number(self) -> str:
        return self._serial_number

    @property
    def product(self):
        return self._product

    @property
    def quantity(self) -> float:
        return self._quantity

    @property
    def state(self):
        return self._state

    @property
    def location(self):
        return self._location

    def _transition(self, new_state) -> None:
        self._state = new_state

    def _notify_stock_changed(self) -> None:
        """Публикация события изменения остатка (FR-11) через Наблюдателя."""
        if self._stock_subject is not None and self._location is not None:
            self._stock_subject.publish(self._location.code, self._quantity)

    # --- делегирование операций объекту-состоянию ---
    def accept(self) -> None:
        self._state.accept()

    def place_to_location(self, location) -> None:
        self._state.place_to_location(location)

    def reserve(self, order_ref: str, author_id: int) -> None:
        self._state.reserve(order_ref, author_id)

    def ship(self, author_id: int) -> None:
        self._state.ship(author_id)

    def write_off(self, reason: str) -> None:
        self._state.write_off(reason)

    def release(self) -> None:
        self._state.release()

    def __repr__(self) -> str:
        return f"Batch({self._serial_number}, {self._product.sku}, q={self._quantity})"

"""Паттерн Состояние: иерархия BatchState (ЛР4)."""


class InvalidStateTransition(RuntimeError):
    """Операция запрещена в текущем состоянии партии."""


class BatchState:
    """Абстрактное состояние партии. Запрещённые операции бросают исключение."""

    def __init__(self, batch):
        self._batch = batch

    def accept(self) -> None:
        raise InvalidStateTransition(f"{type(self).__name__}: accept() запрещён")

    def place_to_location(self, location) -> None:
        raise InvalidStateTransition(f"{type(self).__name__}: place_to_location() запрещён")

    def reserve(self, order_ref: str, author_id: int) -> None:
        raise InvalidStateTransition(f"{type(self).__name__}: reserve() запрещён")

    def ship(self, author_id: int) -> None:
        raise InvalidStateTransition(f"{type(self).__name__}: ship() запрещён")

    def write_off(self, reason: str) -> None:
        raise InvalidStateTransition(f"{type(self).__name__}: write_off() запрещён")

    def release(self) -> None:
        raise InvalidStateTransition(f"{type(self).__name__}: release() запрещён")


class DraftState(BatchState):
    """Черновик: партия создана приходной накладной, скан не пройден."""

    def accept(self) -> None:
        self._batch._transition(AcceptedState(self._batch))

    def write_off(self, reason: str) -> None:
        self._batch._transition(WrittenOffState(self._batch))


class AcceptedState(BatchState):
    """Принята: серийный номер присвоен (FR-03), ждёт размещения."""

    def place_to_location(self, location) -> None:
        if not location.is_free:
            raise ValueError(f"Ячейка {location.code} занята — нужна свободная")
        location.occupy()
        self._batch._location = location
        self._batch._transition(OnHandState(self._batch))
        self._batch._notify_stock_changed()


class OnHandState(BatchState):
    """На складе: участвует в свободном остатке (FR-06)."""

    def reserve(self, order_ref: str, author_id: int) -> None:
    if not order_ref or not order_ref.strip():
        raise ValueError("Ссылка на заказ обязательна (FR-04)")
    self._batch._transition(ReservedState(self._batch, order_ref, author_id))


    def ship(self, author_id: int) -> None:
        self._batch._transition(ShippedState(self._batch))
        self._batch._notify_stock_changed()

    def write_off(self, reason: str) -> None:
        self._batch._transition(WrittenOffState(self._batch))
        self._batch._notify_stock_changed()


class ReservedState(BatchState):
    """Зарезервирована: отгрузка только автору резерва (FR-05)."""

    def __init__(self, batch, order_ref: str, author_id: int):
        super().__init__(batch)
        self._order_ref = order_ref
        self._author_id = author_id

    @property
    def author_id(self) -> int:
        return self._author_id

    @property
    def order_ref(self) -> str:
        return self._order_ref

    def ship(self, author_id: int) -> None:
        if author_id != self._author_id:
            raise PermissionError("Отгрузка зарезервированной партии запрещена (FR-05)")
        self._batch._transition(ShippedState(self._batch))
        self._batch._notify_stock_changed()

    def release(self) -> None:
        self._batch._transition(OnHandState(self._batch))

    def write_off(self, reason: str) -> None:
        self._batch._transition(WrittenOffState(self._batch))
        self._batch._notify_stock_changed()


class ShippedState(BatchState):
    """Терминальное состояние: отгружена (FR-07)."""


class WrittenOffState(BatchState):
    """Терминальное состояние: списана."""

"""Паттерн Наблюдатель: субъект и подписчики (FR-11)."""
from abc import ABC, abstractmethod
from observation.events import StockLevelChangedEvent


class IStockObserver(ABC):
    """Контракт подписчика на события остатков."""

    @abstractmethod
    def on_stock_changed(self, event: StockLevelChangedEvent) -> None:
        ...


class StockSubject:
    """Тот, за кем следят: рассылает события всем подписчикам."""

    def __init__(self):
        self._observers: list[IStockObserver] = []

    def attach(self, observer: IStockObserver) -> None:
        self._observers.append(observer)

    def detach(self, observer: IStockObserver) -> None:
        self._observers.remove(observer)

    def publish(self, location_code: str, new_qty: float) -> None:
        event = StockLevelChangedEvent(location_code, new_qty)
        for observer in list(self._observers):
            observer.on_stock_changed(event)


class ReorderNotifier(IStockObserver):
    """Уведомляет менеджера закупок, когда остаток ниже минимума (FR-11)."""

    def __init__(self, threshold: float):
        self._threshold = threshold
        self.alerts: list[str] = []

    def on_stock_changed(self, event: StockLevelChangedEvent) -> None:
        if event.new_qty < self._threshold:
            self.alerts.append(
                f"ДОЗАКАЗ: ячейка {event.location_code}, остаток {event.new_qty} "
                f"< минимума {self._threshold}"
            )


class LowStockLogger:
    """Наблюдатель: пишет все события изменения остатков в файл-журнал.

    Отдельно от ReorderNotifier: тот следит за порогом (FR-11),
    этот ведёт аудиторский след всех движений товара.
    """

    def __init__(self, log_path: str = "stock_log.txt") -> None:
        self._log_path = log_path

    def on_stock_changed(self, event: StockLevelChangedEvent) -> None:
        line = (f"{event.location_code}: {event.old_qty} -> {event.new_qty} "
                f"{'НИЖЕ МИНИМУМА!' if event.new_qty < event.threshold else ''}\n")
        with open(self._log_path, "a", encoding="utf-8") as f:
            f.write(line)

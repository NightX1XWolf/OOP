from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum

# ---------- Иерархия документов (наследование подтипов) ----------

class DocumentStatus(Enum):
    DRAFT = "Черновик"
    POSTED = "Проведён"
    CANCELLED = "Отменён"


class Document(ABC):
    """Базовый абстрактный класс документооборота."""

    def __init__(self, doc_number: str, author_id: int):
        if not doc_number:
            raise ValueError("Номер документа обязателен")
        self._doc_number = doc_number
        self._author_id = author_id
        self._status = DocumentStatus.DRAFT

    @property
    def number(self) -> str:
        return self._doc_number

    @property
    def status(self) -> DocumentStatus:
        return self._status

    @abstractmethod
    def validate(self) -> bool:
        """Специфичная проверка конкретного вида документа."""

    def has_dependents(self) -> bool:
        """Документ является основанием для других документов (FR-13)."""
        return False

    def post(self, user_id: int) -> None:
        if user_id != self._author_id:
            raise PermissionError("Проводить может только автор документа")
        if self._status is not DocumentStatus.DRAFT:
            raise RuntimeError(
                f"Проведение невозможно: статус {self._status.value}")
        if not self.validate():
            raise ValueError("Документ не прошёл проверку")
        self._status = DocumentStatus.POSTED

    def unpost(self, user_id: int) -> None:
        if user_id != self._author_id:
            raise PermissionError("Отменять может только автор документа")
        if self._status is not DocumentStatus.POSTED:
            raise RuntimeError("Отменять можно только проведённый документ")
        if self.has_dependents():
            raise RuntimeError(
                "Документ является основанием для цепочек (FR-13)")
        self._status = DocumentStatus.CANCELLED


class GoodsReceiptNote(Document):
    """Приходная накладная: проводится только с валидным УПД."""

    def __init__(self, doc_number: str, author_id: int, supplier_udp: str):
        super().__init__(doc_number, author_id)
        self.supplier_udp = supplier_udp

    def validate(self) -> bool:
        return bool(self.supplier_udp)


class GoodsIssueNote(Document):
    """Расходная накладная: требует хотя бы одной зарезервированной партии."""

    def __init__(self, doc_number: str, author_id: int,
                 reserved_batches: int = 0):
        super().__init__(doc_number, author_id)
        self.reserved_batches = reserved_batches

    def validate(self) -> bool:
        return self.reserved_batches > 0


class WriteOffAct(Document):
    """Акт списания: требует подтверждения отклонений инвентаризации."""

    def __init__(self, doc_number: str, author_id: int,
                 deviations_confirmed: bool = False):
        super().__init__(doc_number, author_id)
        self.deviations_confirmed = deviations_confirmed

    def validate(self) -> bool:
        return self.deviations_confirmed


# ---------- Паттерн Команда ----------

class ICommand(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    def execute(self) -> None: ...

    @abstractmethod
    def undo(self) -> None: ...


class PostDocumentCommand(ICommand):
    def __init__(self, doc: Document, user_id: int):
        self._doc = doc
        self._user_id = user_id

    @property
    def name(self) -> str:
        return f"Проведение документа {self._doc.number}"

    def execute(self) -> None:
        self._doc.post(self._user_id)

    def undo(self) -> None:
        self._doc.unpost(self._user_id)


class CommandHistory:
    """Invoker: применяет команды и поддерживает многоуровневую отмену."""

    def __init__(self):
        self._history: list[ICommand] = []

    def push(self, cmd: ICommand) -> None:
        cmd.execute()
        self._history.append(cmd)

    def undo_last(self) -> None:
        if not self._history:
            raise IndexError("Нет операций для отмены")
        self._history.pop().undo()


# ---------- Паттерн Наблюдатель ----------

@dataclass(frozen=True)
class StockLevelChangedEvent:
    location_code: str
    old_qty: float
    new_qty: float


class IStockObserver(ABC):
    @abstractmethod
    def on_stock_changed(self, event: StockLevelChangedEvent) -> None: ...


class StockSubject:
    def __init__(self):
        self._observers: list[IStockObserver] = []

    def attach(self, observer: IStockObserver) -> None:
        self._observers.append(observer)

    def detach(self, observer: IStockObserver) -> None:
        self._observers.remove(observer)

    def notify_all(self, event: StockLevelChangedEvent) -> None:
        for observer in self._observers:
            observer.on_stock_changed(event)


class ReorderNotifier(IStockObserver):
    """Уведомляет менеджера, когда остаток ниже минимума (FR-11)."""

    def __init__(self, threshold: float):
        self._threshold = threshold

    def on_stock_changed(self, event: StockLevelChangedEvent) -> None:
        if event.new_qty < self._threshold:
            print(f"[Уведомление] Ячейка {event.location_code}: остаток "
                  f"{event.new_qty} ниже минимума {self._threshold}")


# ---------- Паттерн Фабричный метод ----------

class DocumentFactory(ABC):
    @abstractmethod
    def create_document(self, doc_number: str, author_id: int) -> Document: ...


class ReceiptFactory(DocumentFactory):
    def create_document(self, doc_number: str, author_id: int) -> Document:
        return GoodsReceiptNote(doc_number, author_id, supplier_udp="")


class IssueFactory(DocumentFactory):
    def create_document(self, doc_number: str, author_id: int) -> Document:
        return GoodsIssueNote(doc_number, author_id)


class WriteOffFactory(DocumentFactory):
    def create_document(self, doc_number: str, author_id: int) -> Document:
        return WriteOffAct(doc_number, author_id)


# ---------- Модульные тесты ----------

class PatternsTest:
    def run(self) -> None:
        self.test_command_undo()
        self.test_command_permission()
        self.test_observer()
        self.test_factory()
        print("Все тесты пройдены")

    def test_command_undo(self) -> None:
        doc = GoodsReceiptNote("PN-1", author_id=1, supplier_udp="UDP-001")
        history = CommandHistory()
        history.push(PostDocumentCommand(doc, user_id=1))
        assert doc.status is DocumentStatus.POSTED
        history.undo_last()
        assert doc.status is DocumentStatus.CANCELLED

    def test_command_permission(self) -> None:
        doc = GoodsIssueNote("RN-1", author_id=2, reserved_batches=3)
        history = CommandHistory()
        try:
            history.push(PostDocumentCommand(doc, user_id=1))
            assert False, "ожидалось PermissionError"
        except PermissionError:
            pass

    def test_observer(self) -> None:
        subject = StockSubject()
        subject.attach(ReorderNotifier(threshold=10.0))
        subject.notify_all(StockLevelChangedEvent("A-1-1", 15.0, 7.0))

    def test_factory(self) -> None:
        doc = ReceiptFactory().create_document("PN-2", author_id=1)
        assert isinstance(doc, GoodsReceiptNote)
        doc = IssueFactory().create_document("RN-2", author_id=1)
        assert isinstance(doc, GoodsIssueNote)


if __name__ == "__main__":
    PatternsTest().run()

"""Абстрактный документ с жизненным циклом DRAFT -> POSTED -> CANCELLED."""
from abc import ABC, abstractmethod
from enum import Enum


class DocumentStatus(Enum):
    DRAFT = "черновик"
    POSTED = "проведён"
    CANCELLED = "отменён"


class Document(ABC):
    """Базовый класс документооборота: постинг, отмена, валидация."""

    def __init__(self, doc_number: str, author_id: int):
        self._doc_number = doc_number
        self._author_id = author_id
        self._status = DocumentStatus.DRAFT
        self._lines: list = []

    @property
    def doc_number(self) -> str:
        return self._doc_number

    @property
    def author_id(self) -> int:
        return self._author_id

    @property
    def status(self) -> DocumentStatus:
        return self._status

    @property
    def lines(self) -> list:
        return list(self._lines)

    def add_line(self, product, quantity: float, price: float = 0.0) -> None:
        self._lines.append(DocumentLine(product, quantity, price))

    @abstractmethod
    def validate(self) -> bool:
        """Предусловие постинга: каждый тип документа проверяет себя сам."""

    @abstractmethod
    def _apply(self) -> None:
        """Применение строк к складу — у каждого типа своя логика."""

    def _is_basis_for_chain(self) -> bool:
        """FR-13: является ли документ основанием для цепочки документов."""
        return False

    def post(self, user_id: int) -> None:
        """Провести документ. Предусловия: DRAFT, автор, validate()=True."""
        if self._status is not DocumentStatus.DRAFT:
            raise RuntimeError(f"Документ {self._doc_number}: постинг не из черновика")
        if user_id != self._author_id:
            raise PermissionError("Проводить может только автор документа")
        if not self.validate():
            raise ValueError(f"Документ {self._doc_number}: проверка не пройдена")
        self._apply()
        self._status = DocumentStatus.POSTED

    def unpost(self, user_id: int) -> None:
        """Отменить проведение (FR-13)."""
        if self._status is not DocumentStatus.POSTED:
            raise RuntimeError(f"Документ {self._doc_number}: не проведён")
        if user_id != self._author_id:
            raise PermissionError("Отменять может только автор документа")
        if self._is_basis_for_chain():
            raise RuntimeError("Документ является основанием для цепочек (FR-13)")
        self._status = DocumentStatus.CANCELLED


class DocumentLine:
    """Строка документа: товар, количество, цена; amount — производный."""

    def __init__(self, product, quantity: float, price: float = 0.0):
        self._product = product
        self._quantity = quantity
        self._price = price

    @property
    def product(self):
        return self._product

    @property
    def quantity(self) -> float:
        return self._quantity

    @property
    def amount(self) -> float:
        return self._quantity * self._price

"""Команды проведения и отмены проведения документов."""
from commands.command import ICommand


class PostDocumentCommand(ICommand):
    """Провести документ (запрос как объект)."""

    def __init__(self, document):
        self._document = document

    @property
    def name(self) -> str:
        return f"Проведение {self._document.doc_number}"

    def execute(self) -> None:
        self._document.post(self._document.author_id)

    def undo(self) -> None:
        self._document.unpost(self._document.author_id)


class UnpostDocumentCommand(ICommand):
    """Отменить проведение (симметричная пара)."""

    def __init__(self, document):
        self._document = document

    @property
    def name(self) -> str:
        return f"Отмена проведения {self._document.doc_number}"

    def execute(self) -> None:
        self._document.unpost(self._document.author_id)

    def undo(self) -> None:
        self._document.post(self._document.author_id)

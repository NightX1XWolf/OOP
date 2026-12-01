"""Паттерн Команда: базовый контракт undo/redo (FR-13)."""
from abc import ABC, abstractmethod


class ICommand(ABC):
    """Команда: имя для журнала, выполнить, откатить."""

    @property
    @abstractmethod
    def name(self) -> str:
        ...

    @abstractmethod
    def execute(self) -> None:
        ...

    @abstractmethod
    def undo(self) -> None:
        ...


class CommandHistory:
    """Стек выполненных команд: многоуровневая отмена."""

    def __init__(self):
        self._history: list[ICommand] = []

    def push(self, command: ICommand) -> None:
        self._history.append(command)

    def undo_last(self) -> None:
        if not self._history:
            raise RuntimeError("История команд пуста")
        command = self._history.pop()
        command.undo()

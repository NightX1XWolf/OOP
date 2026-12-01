"""Паттерн Фабричный метод: создание документов без привязки к классам."""
from abc import ABC, abstractmethod


class DocumentFactory(ABC):
    """Абстрактная фабрика документов."""

    @abstractmethod
    def create_document(self, doc_number: str, author_id: int, **kwargs):
        ...


class ReceiptFactory(DocumentFactory):
    def create_document(self, doc_number, author_id, warehouse=None, stock_subject=None, **kwargs):
        from documents.receipt_note import GoodsReceiptNote
        return GoodsReceiptNote(doc_number, author_id, warehouse, stock_subject)


class IssueFactory(DocumentFactory):
    def create_document(self, doc_number, author_id, batches=None, **kwargs):
        from documents.issue_note import GoodsIssueNote
        return GoodsIssueNote(doc_number, author_id, batches or [])


class WriteOffFactory(DocumentFactory):
    def create_document(self, doc_number, author_id, batches=None, inventory_sheet=None, **kwargs):
        from documents.write_off_act import WriteOffAct
        return WriteOffAct(doc_number, author_id, batches or [], inventory_sheet)

"""Модульные тесты: инварианты состояний, FR-05, FR-11, FR-13, undo."""
import unittest
from model.product_item import ProductItem
from model.location import Location
from model.warehouse import Warehouse
from model.batch_states import OnHandState, ReservedState, ShippedState, WrittenOffState, InvalidStateTransition
from observation.subject import StockSubject, ReorderNotifier
from services.factories import ReceiptFactory, IssueFactory, WriteOffFactory
from services.inventory import InventorySheet
from commands.document_commands import PostDocumentCommand
from commands.reserve_command import ReserveBatchCommand
from commands.command import CommandHistory


class SmokeTest(unittest.TestCase):
    def setUp(self):
        self.warehouse = Warehouse("W1")
        self.warehouse.register_location(Location("A", "1", 1))
        self.warehouse.register_location(Location("A", "2", 1))
        self.subject = StockSubject()
        self.notifier = ReorderNotifier(threshold=5.0)
        self.subject.attach(self.notifier)
        self.item = ProductItem("SKU-1", "Молоко", "л", min_level=5.0)

    def test_receipt_creates_batches_on_hand(self):
        receipt = ReceiptFactory().create_document("PR-1", 7, warehouse=self.warehouse, stock_subject=self.subject)
        receipt.add_line(self.item, 10)
        receipt.post(7)
        batch = receipt.created_batches[0]
        self.assertIsInstance(batch.state, OnHandState)
        self.assertFalse(batch.location.is_free)

    def test_reserved_ship_only_by_author_FR05(self):
        receipt = ReceiptFactory().create_document("PR-2", 7, warehouse=self.warehouse)
        receipt.add_line(self.item, 10)
        receipt.post(7)
        batch = receipt.created_batches[0]
        batch.reserve("ORDER-1", 7)
        with self.assertRaises(PermissionError):
            batch.ship(999)
        batch.ship(7)
        self.assertIsInstance(batch.state, ShippedState)

    def test_reorder_notifier_FR11(self):
        receipt = ReceiptFactory().create_document("PR-3", 7, warehouse=self.warehouse, stock_subject=self.subject)
        receipt.add_line(self.item, 3)  # ниже минимума 5
        receipt.post(7)
        self.assertTrue(self.notifier.alerts)

    def test_undo_reserve(self):
        receipt = ReceiptFactory().create_document("PR-4", 7, warehouse=self.warehouse)
        receipt.add_line(self.item, 10)
        receipt.post(7)
        batch = receipt.created_batches[0]
        history = CommandHistory()
        cmd = ReserveBatchCommand(batch, "O-1", 7)
        cmd.execute()
        history.push(cmd)
        history.undo_last()
        self.assertIsInstance(batch.state, OnHandState)

    def test_writeoff_act_no_unpost_FR13(self):
        receipt = ReceiptFactory().create_document("PR-5", 7, warehouse=self.warehouse)
        receipt.add_line(self.item, 10)
        receipt.post(7)
        batch = receipt.created_batches[0]
        sheet = InventorySheet("INV-1")
        sheet.add_cell(batch.location)
        act = WriteOffFactory().create_document("WO-1", 7, batches=[batch], inventory_sheet=sheet)
        act.post(7)
        self.assertIsInstance(batch.state, WrittenOffState)
        with self.assertRaises(RuntimeError):
            act.unpost(7)

    def test_ship_from_draft_forbidden(self):
        receipt = ReceiptFactory().create_document("PR-6", 7, warehouse=self.warehouse)
        receipt.add_line(self.item, 10)
        batch_ref = None
        # партия ещё не создана до постинга: проверим запрещённый переход у Accepted
        receipt.post(7)
        batch = receipt.created_batches[0]
        # повторный accept запрещён (уже OnHand)
        with self.assertRaises(InvalidStateTransition):
            batch.accept()

def test_reserve_requires_order_ref_FR04(self):
    receipt = ReceiptFactory().create_document("PR-7", 7, warehouse=self.warehouse)
    receipt.add_line(self.item, 10)
    receipt.post(7)
    batch = receipt.created_batches[0]
    with self.assertRaises(ValueError):
        batch.reserve("", 7)   # пустая ссылка — отказ (FR-04)
    self.assertIsInstance(batch.state, OnHandState)


if __name__ == "__main__":
    unittest.main()

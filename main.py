"""Демонстрационный сценарий: приёмка -> резерв -> сборка -> списание."""
from model.product_item import ProductItem
from model.location import Location
from model.warehouse import Warehouse
from observation.subject import StockSubject, ReorderNotifier
from services.factories import ReceiptFactory, IssueFactory
from commands.document_commands import PostDocumentCommand
from commands.reserve_command import ReserveBatchCommand
from commands.command import CommandHistory


def main():
    warehouse = Warehouse("Складской №1")
    for shelf in "AB":
        for tier in (1, 2):
            warehouse.register_location(Location("A", shelf, tier))

    subject = StockSubject()
    notifier = ReorderNotifier(threshold=5.0)
    subject.attach(notifier)

    milk = ProductItem("SKU-001", "Молоко", "л", min_level=5.0)
    receipt = ReceiptFactory().create_document("PR-001", 42, warehouse=warehouse, stock_subject=subject)
    receipt.add_line(milk, quantity=3)

    history = CommandHistory()
    cmd = PostDocumentCommand(receipt)
    cmd.execute()
    history.push(cmd)
    print("Проведено:", receipt.status.value, "партий создано:", len(receipt.created_batches))

    batch = receipt.created_batches[0]
    reserve = ReserveBatchCommand(batch, order_ref="ORDER-77", author_id=42)
    reserve.execute()
    history.push(reserve)
    print("Партия:", batch.serial_number, "->", type(batch.state).__name__)

    history.undo_last()  # откат резерва
    print("После undo:", type(batch.state).__name__)
    reserve.execute()

    issue = IssueFactory().create_document("IS-001", 42, batches=[batch])
    issue.post(42)
    print("Партия после отгрузки:", type(batch.state).__name__)
    print("Уведомления FR-11:", notifier.alerts)


if __name__ == "__main__":
    main()


subject.attach(LowStockLogger("stock_log.txt"))

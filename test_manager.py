import tempfile
import unittest
from datetime import date
from pathlib import Path

from money_manager.manager import FinanceManager
from money_manager.storage import FileStorage


class FinanceManagerTests(unittest.TestCase):
    def build_manager(self, tmp_path: Path) -> FinanceManager:
        return FinanceManager(FileStorage(tmp_path / "finance_data.json"))

    def test_add_transaction_and_monthly_summary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            manager = self.build_manager(Path(tmp_dir))
            manager.add_transaction(
                "income", 50000, "Salary", "Monthly pay", date(2025, 1, 1)
            )
            manager.add_transaction(
                "expense", 1500, "Food", "Groceries", date(2025, 1, 2)
            )
            manager.add_transaction("expense", 800, "Travel", "Cab", date(2025, 1, 5))

            summary = manager.monthly_summary(2025, 1)

            self.assertEqual(summary["income"], 50000)
            self.assertEqual(summary["expenses"], 2300)
            self.assertEqual(summary["balance"], 47700)
            self.assertEqual(summary["category_totals"], {"Food": 1500, "Travel": 800})
            self.assertEqual(summary["top_category"], ("Food", 1500))

    def test_budget_alert_when_overspent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            manager = self.build_manager(Path(tmp_dir))
            manager.set_budget("Food", 1000)
            _, alerts = manager.add_transaction(
                "expense", 1200, "Food", "Dinner", date(2025, 1, 3)
            )

            self.assertEqual(len(alerts), 1)
            self.assertEqual(alerts[0].status, "overspent")
            self.assertIn("over budget", alerts[0].message())

    def test_data_persists_to_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            storage = FileStorage(Path(tmp_dir) / "finance_data.json")
            manager = FinanceManager(storage)
            manager.add_transaction(
                "income", 2500, "Freelance", "Client work", date(2025, 2, 4)
            )
            manager.set_budget("Shopping", 2000)

            reloaded = FinanceManager(storage)

            self.assertEqual(len(reloaded.transactions), 1)
            self.assertEqual(reloaded.transactions[0].category, "Freelance")
            self.assertEqual(reloaded.budgets["Shopping"], 2000)


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
from typing import Optional

from .manager import DEFAULT_CATEGORIES, FinanceManager


class MoneyManagerCLI:
    def __init__(self, manager: Optional[FinanceManager] = None) -> None:
        self.manager = manager or FinanceManager()

    def run(self) -> None:
        print("\nMoney Management App")
        print("Track income, expenses, budgets, and monthly reports.\n")

        while True:
            self._print_menu()
            choice = input("Choose an option: ").strip()

            try:
                if choice == "1":
                    self._add_transaction("income")
                elif choice == "2":
                    self._add_transaction("expense")
                elif choice == "3":
                    self._set_budget()
                elif choice == "4":
                    self._show_transactions()
                elif choice == "5":
                    self._show_monthly_summary()
                elif choice == "6":
                    self._show_budget_alerts()
                elif choice == "7":
                    self._export_csv()
                elif choice == "8":
                    self._delete_transaction()
                elif choice == "9":
                    print("Goodbye. Your data has been saved.")
                    break
                else:
                    print("Please choose a valid option from 1 to 9.")
            except ValueError as error:
                print(f"Error: {error}")

    def _print_menu(self) -> None:
        print("\n1. Add income")
        print("2. Add expense")
        print("3. Set category budget")
        print("4. View transactions")
        print("5. Generate monthly summary")
        print("6. View budget alerts")
        print("7. Export transactions to CSV")
        print("8. Delete transaction")
        print("9. Exit")

    def _add_transaction(self, kind: str) -> None:
        category = self._read_category()
        amount = self._read_float("Amount: ")
        note = input("Note (optional): ").strip()
        transaction_date = self._read_date("Date YYYY-MM-DD (blank for today): ")

        transaction, alerts = self.manager.add_transaction(
            kind=kind,
            amount=amount,
            category=category,
            note=note,
            transaction_date=transaction_date,
        )
        print(f"Saved transaction #{transaction.transaction_id}.")
        for alert in alerts:
            print(alert.message())

    def _set_budget(self) -> None:
        category = self._read_category()
        amount = self._read_float("Monthly budget amount: ")
        self.manager.set_budget(category, amount)
        print(f"Budget saved for {category.title()}: {amount:.2f}")

    def _show_transactions(self) -> None:
        transactions = self.manager.list_transactions()
        if not transactions:
            print("No transactions found.")
            return

        print("\nID | Date       | Type    | Category      | Amount    | Note")
        print("-" * 70)
        for transaction in transactions:
            print(
                f"{transaction.transaction_id:<2} | "
                f"{transaction.transaction_date} | "
                f"{transaction.kind:<7} | "
                f"{transaction.category:<13} | "
                f"{transaction.amount:>8.2f} | "
                f"{transaction.note}"
            )

    def _show_monthly_summary(self) -> None:
        today = date.today()
        year_text = input(f"Year (blank for {today.year}): ").strip()
        month_text = input(f"Month 1-12 (blank for {today.month}): ").strip()
        year = int(year_text) if year_text else today.year
        month = int(month_text) if month_text else today.month

        if month < 1 or month > 12:
            raise ValueError("Month must be between 1 and 12.")

        summary = self.manager.monthly_summary(year, month)
        print(f"\nSummary for {year}-{month:02d}")
        print(f"Transactions: {summary['transaction_count']}")
        print(f"Income:       {summary['income']:.2f}")
        print(f"Expenses:     {summary['expenses']:.2f}")
        print(f"Balance:      {summary['balance']:.2f}")

        print("\nExpense categories")
        category_totals = summary["category_totals"]
        if category_totals:
            for category, total in category_totals.items():
                print(f"- {category}: {total:.2f}")
        else:
            print("- No expenses recorded.")

        if summary["top_category"]:
            category, total = summary["top_category"]
            print(f"\nHighest spending: {category} ({total:.2f})")

        alerts = summary["alerts"]
        if alerts:
            print("\nBudget alerts")
            for alert in alerts:
                print(f"- {alert.message()}")

    def _show_budget_alerts(self) -> None:
        alerts = self.manager.all_budget_alerts()
        if not alerts:
            print("No budget alerts right now.")
            return
        for alert in alerts:
            print(alert.message())

    def _export_csv(self) -> None:
        output = input("CSV path (blank for reports/transactions.csv): ").strip()
        output_path = Path(output or "reports/transactions.csv")
        saved_path = self.manager.storage.export_csv(
            self.manager.list_transactions(), output_path
        )
        print(f"Exported transactions to {saved_path}")

    def _delete_transaction(self) -> None:
        transaction_id = int(input("Transaction ID to delete: ").strip())
        if self.manager.delete_transaction(transaction_id):
            print("Transaction deleted.")
        else:
            print("Transaction not found.")

    def _read_category(self) -> str:
        print("\nCategories:")
        for index, category in enumerate(sorted(DEFAULT_CATEGORIES), start=1):
            print(f"{index}. {category}")
        category = input("Category name or number: ").strip()
        if category.isdigit():
            categories = sorted(DEFAULT_CATEGORIES)
            index = int(category) - 1
            if index < 0 or index >= len(categories):
                raise ValueError("Invalid category number.")
            return categories[index]
        if not category:
            raise ValueError("Category cannot be empty.")
        return category

    def _read_float(self, prompt: str) -> float:
        value = float(input(prompt).strip())
        if value <= 0:
            raise ValueError("Amount must be greater than zero.")
        return value

    def _read_date(self, prompt: str) -> date:
        text = input(prompt).strip()
        if not text:
            return date.today()
        return datetime.strptime(text, "%Y-%m-%d").date()

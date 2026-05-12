from __future__ import annotations

from collections import defaultdict
from datetime import date
from typing import Dict, Iterable, List, Optional, Tuple

from .models import BudgetAlert, Transaction, TransactionType
from .storage import FileStorage


DEFAULT_CATEGORIES = [
    "Food",
    "Travel",
    "Rent",
    "Utilities",
    "Shopping",
    "Health",
    "Education",
    "Entertainment",
    "Savings",
    "Salary",
    "Freelance",
    "Investment",
    "Other",
]


class FinanceManager:
    """Core app logic using lists, dictionaries, sets, and grouped totals."""

    def __init__(self, storage: Optional[FileStorage] = None) -> None:
        self.storage = storage or FileStorage()
        raw_data = self.storage.load()
        self.transactions: List[Transaction] = [
            Transaction.from_dict(item) for item in raw_data.get("transactions", [])
        ]
        self.budgets: Dict[str, float] = {
            category.title(): float(amount)
            for category, amount in raw_data.get("budgets", {}).items()
        }
        self.categories = set(DEFAULT_CATEGORIES)
        self.categories.update(transaction.category for transaction in self.transactions)
        self.categories.update(self.budgets)

    def add_transaction(
        self,
        kind: TransactionType,
        amount: float,
        category: str,
        note: str = "",
        transaction_date: Optional[date] = None,
    ) -> Tuple[Transaction, List[BudgetAlert]]:
        transaction = Transaction(
            transaction_id=self._next_transaction_id(),
            kind=kind,
            amount=amount,
            category=category,
            note=note,
            transaction_date=transaction_date or date.today(),
        )
        self.transactions.append(transaction)
        self.categories.add(transaction.category)
        self.save()

        alerts: List[BudgetAlert] = []
        if transaction.kind == "expense":
            alert = self.budget_alert_for_category(transaction.category)
            if alert:
                alerts.append(alert)
        return transaction, alerts

    def delete_transaction(self, transaction_id: int) -> bool:
        original_count = len(self.transactions)
        self.transactions = [
            transaction
            for transaction in self.transactions
            if transaction.transaction_id != transaction_id
        ]
        deleted = len(self.transactions) != original_count
        if deleted:
            self.save()
        return deleted

    def set_budget(self, category: str, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Budget amount must be greater than zero.")
        normalized = category.strip().title()
        self.budgets[normalized] = amount
        self.categories.add(normalized)
        self.save()

    def list_transactions(
        self,
        kind: Optional[TransactionType] = None,
        category: Optional[str] = None,
    ) -> List[Transaction]:
        results = self.transactions
        if kind:
            results = [
                transaction for transaction in results if transaction.kind == kind
            ]
        if category:
            normalized = category.strip().title()
            results = [
                transaction
                for transaction in results
                if transaction.category == normalized
            ]
        return sorted(
            results,
            key=lambda transaction: (
                transaction.transaction_date,
                transaction.transaction_id,
            ),
            reverse=True,
        )

    def monthly_summary(self, year: int, month: int) -> Dict[str, object]:
        month_transactions = [
            transaction
            for transaction in self.transactions
            if transaction.transaction_date.year == year
            and transaction.transaction_date.month == month
        ]

        income = sum(
            transaction.amount
            for transaction in month_transactions
            if transaction.kind == "income"
        )
        expenses = sum(
            transaction.amount
            for transaction in month_transactions
            if transaction.kind == "expense"
        )

        category_totals = defaultdict(float)
        for transaction in month_transactions:
            if transaction.kind == "expense":
                category_totals[transaction.category] += transaction.amount

        top_category = None
        if category_totals:
            top_category = max(category_totals.items(), key=lambda item: item[1])

        return {
            "year": year,
            "month": month,
            "income": income,
            "expenses": expenses,
            "balance": income - expenses,
            "category_totals": dict(sorted(category_totals.items())),
            "top_category": top_category,
            "transaction_count": len(month_transactions),
            "alerts": [alert for alert in self.all_budget_alerts()],
        }

    def all_budget_alerts(self) -> List[BudgetAlert]:
        alerts = []
        for category in sorted(self.budgets):
            alert = self.budget_alert_for_category(category)
            if alert:
                alerts.append(alert)
        return alerts

    def budget_alert_for_category(self, category: str) -> Optional[BudgetAlert]:
        normalized = category.strip().title()
        budget = self.budgets.get(normalized)
        if not budget:
            return None

        spent = sum(
            transaction.amount
            for transaction in self.transactions
            if transaction.kind == "expense" and transaction.category == normalized
        )
        percentage = (spent / budget) * 100
        if spent > budget:
            return BudgetAlert(normalized, spent, budget, percentage, "overspent")
        if percentage >= 80:
            return BudgetAlert(normalized, spent, budget, percentage, "warning")
        return None

    def category_totals(self, transactions: Iterable[Transaction]) -> Dict[str, float]:
        totals = defaultdict(float)
        for transaction in transactions:
            totals[transaction.category] += transaction.amount
        return dict(sorted(totals.items()))

    def save(self) -> None:
        self.storage.save(self.transactions, self.budgets)

    def _next_transaction_id(self) -> int:
        if not self.transactions:
            return 1
        return max(transaction.transaction_id for transaction in self.transactions) + 1

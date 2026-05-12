from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date, datetime
from typing import Any, Dict, Literal


TransactionType = Literal["income", "expense"]


@dataclass
class Transaction:
    """A single income or expense entry."""

    transaction_id: int
    kind: TransactionType
    amount: float
    category: str
    note: str
    transaction_date: date

    def __post_init__(self) -> None:
        if self.kind not in ("income", "expense"):
            raise ValueError("Transaction kind must be 'income' or 'expense'.")
        if self.amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        self.category = self.category.strip().title()
        self.note = self.note.strip()

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Transaction":
        return cls(
            transaction_id=int(data["transaction_id"]),
            kind=data["kind"],
            amount=float(data["amount"]),
            category=str(data["category"]),
            note=str(data.get("note", "")),
            transaction_date=datetime.strptime(
                str(data["transaction_date"]), "%Y-%m-%d"
            ).date(),
        )

    def to_dict(self) -> Dict[str, Any]:
        payload = asdict(self)
        payload["transaction_date"] = self.transaction_date.isoformat()
        return payload


@dataclass
class BudgetAlert:
    category: str
    spent: float
    budget: float
    percentage: float
    status: str

    def message(self) -> str:
        if self.status == "overspent":
            return (
                f"Overspending alert: {self.category} is over budget by "
                f"{self.spent - self.budget:.2f}."
            )
        return (
            f"Budget warning: {self.category} has used "
            f"{self.percentage:.1f}% of its budget."
        )

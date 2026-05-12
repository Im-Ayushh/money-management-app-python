from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List

from .models import Transaction


class FileStorage:
    """Persists app data to JSON and exports transactions to CSV."""

    def __init__(self, data_file: str | Path = "data/finance_data.json") -> None:
        self.data_file = Path(data_file)

    def load(self) -> Dict[str, Any]:
        if not self.data_file.exists():
            return {"transactions": [], "budgets": {}}

        with self.data_file.open("r", encoding="utf-8") as file:
            data = json.load(file)

        return {
            "transactions": data.get("transactions", []),
            "budgets": data.get("budgets", {}),
        }

    def save(self, transactions: Iterable[Transaction], budgets: Dict[str, float]) -> None:
        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "transactions": [transaction.to_dict() for transaction in transactions],
            "budgets": budgets,
        }

        with self.data_file.open("w", encoding="utf-8") as file:
            json.dump(payload, file, indent=2)

    def export_csv(
        self, transactions: Iterable[Transaction], output_file: str | Path
    ) -> Path:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with output_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "transaction_id",
                    "kind",
                    "amount",
                    "category",
                    "note",
                    "transaction_date",
                ],
            )
            writer.writeheader()
            for transaction in transactions:
                writer.writerow(transaction.to_dict())

        return output_path

    def load_transactions(self) -> List[Transaction]:
        data = self.load()
        return [
            Transaction.from_dict(transaction)
            for transaction in data.get("transactions", [])
        ]

# Money Management App

A command-line personal finance tracker built with Python, OOP, data structures, and file handling. It supports income and expense logging, category-wise budgets, automatic alerts, monthly summaries, and CSV export.

## Features

- Add income and expenses with category, note, amount, and date
- Use 10+ default categories, with support for custom categories
- Store transactions and budgets in a local JSON file
- Generate monthly income, expense, balance, category totals, and top-spending reports
- Show real-time budget warnings at 80% usage and overspending alerts after budget limits are crossed
- Export transactions to CSV for spreadsheet use
- Delete incorrect transactions by ID

## Data Structures Used

- `list` for ordered transaction storage
- `dict` for category budgets and summary totals
- `set` for unique categories
- `defaultdict` for grouped expense calculations
- `dataclass` for clean transaction and alert models

## Project Structure

```text
.
├── main.py
├── money_manager/
│   ├── cli.py
│   ├── manager.py
│   ├── models.py
│   └── storage.py
├── tests/
│   └── test_manager.py
└── README.md
```

## Run The App

```bash
python main.py
```

The app creates `data/finance_data.json` automatically after the first save.

## Run Tests

```bash
python -m unittest discover -s tests
```

The project uses only the Python standard library, so no package installation is required.

## Resume Description

Built a personal finance tracker supporting 10+ expense categories with income and expense logging, transaction categorization, JSON file persistence, monthly summary reports, budget alerts, and CSV export using Python OOP and core data structures.

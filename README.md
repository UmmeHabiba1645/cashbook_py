# Small Business Cashbook

## Problem Statement
Small business owners need a simple way to record daily income and
expense transactions and to know, at a glance, their current cash
balance and how it changed over a given day or month. This project
implements that as a command-line Python application.

## Objective
Build a Python application that:
- Records transactions with date, description, type (Income/Expense), and amount.
- Persists transactions between runs.
- Produces an accurate running cash balance.
- Generates daily and monthly reports summarizing income, expense, and balance.

## Features
- **Add transactions** with full input validation (date format, positive
  numeric amount, valid type, non-empty description).
- **View all transactions**, sorted chronologically.
- **Search** transactions by keyword in the description (case-insensitive).
- **Filter** transactions by type (Income/Expense) or by a date range.
- **Sort** transactions by date, amount, type, or description.
- **Daily report**: total income, total expense, and net balance for one date.
- **Monthly report**: totals for a whole month plus a day-by-day breakdown.
- **Overall balance** across all recorded transactions.
- **Delete** a transaction by its ID.
- **Export** all transactions to a CSV file (for opening in a spreadsheet).
- Data is stored in a human-readable JSON file and survives restarts.
- Custom exceptions give clear, specific error messages instead of raw
  Python tracebacks.

## Technologies Used
- Python 3 (standard library only — no paid or third-party dependencies)
- `json` — data persistence
- `csv` — export feature
- `datetime` — date validation and default "today" values
- `unittest` — automated test suite

This satisfies the zero-cost requirement: nothing beyond a standard
Python 3 installation is needed to run or test the project.

## Project Structure
```
cashbook_project/
├── main.py                  # CLI entry point (menu-driven interface)
├── cashbook/
│   ├── __init__.py
│   ├── models.py             # Transaction class + validation
│   ├── manager.py            # Cashbook class: core business logic
│   ├── store.py               # JSONStore: file persistence
│   ├── reports.py              # Console-friendly report formatting
│   └── exceptions.py            # Custom exception hierarchy
├── tests/
│   └── test_cashbook.py          # 14 automated unit tests
├── data/
│   └── transactions.json          # Data file (auto-created on first run)
├── screenshots/                    # Demonstration evidence
├── TEST_CASES.md                    # Written test case documentation
├── PROJECT_REPORT.md                 # Development report
└── README.md
```

## Installation / Setup
1. Ensure Python 3.8+ is installed (`python3 --version`).
2. No external packages are required — the project uses only the
   standard library.
3. Clone or copy the `cashbook_project` folder to your machine.

## How to Run
From inside the `cashbook_project` folder:
```bash
python3 main.py
```
You will see a numbered menu. Enter a number and follow the prompts.
Example, to reproduce the brief's test case:
```
Select an option: 1
Date (YYYY-MM-DD), leave blank for today:
Description: Sale
Type (Income/Expense): Income
Amount: 2500
Added: [   1] 2026-08-20  Income   +   2500.00  Sale
```

### Running the automated tests
```bash
python3 -m unittest discover -s tests -v
```

## Testing Details
See `TEST_CASES.md` for the full list. In summary, the automated suite
(`tests/test_cashbook.py`) contains **14 unit tests** covering:
- Normal transactions (income and expense)
- Invalid amount (negative, zero, non-numeric)
- Invalid date format
- Invalid transaction type
- Missing/empty description
- Duplicate entries (same data, unique IDs)
- Deleting a non-existent transaction (boundary case)
- Daily and monthly report correctness
- Case-insensitive search
- Data persistence across reloads

All 14 tests pass (see `screenshots/02_unit_tests_passing.png`).

## Limitations
- Single-user, single-file storage (no concurrent access support).
- No editing of an existing transaction — a transaction must be
  deleted and re-added to correct it.
- Command-line interface only; no GUI or web front end.
- No multi-currency support; amounts are treated as a single currency.

## Future Improvements
- Add an "edit transaction" feature.
- Add a simple GUI (e.g. with `tkinter`, still zero-cost) or a web UI.
- Add category tags (e.g. "Utilities", "Sales") for more detailed reports.
- Add yearly reports and simple charts (e.g. matplotlib bar chart of
  monthly balances).
- Support multiple cashbooks/accounts in one application.

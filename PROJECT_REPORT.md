# Project Report — Small Business Cashbook

## 1. Problem Understanding
A small business needs to log every cash-affecting event (a sale, a
bill payment, rent, etc.) and be able to answer two recurring
questions: "What's my balance right now?" and "How did my cash move
on a given day/month?" The brief specifies four fields per record
(date, description, type, amount), a requirement to compute an
accurate balance, and a report output — so the core of the system is
really a validated, persisted list of transactions plus some
aggregation logic on top of it.

## 2. Proposed Approach
The application is split into clear layers so each piece can be
reasoned about (and tested) independently:

- **Model layer** (`models.py`) — a `Transaction` class that owns
  validation. Nothing gets into the system without a valid date,
  type, amount, and description.
- **Persistence layer** (`store.py`) — a `JSONStore` that only knows
  how to read/write a list of plain dictionaries to disk. It has no
  idea what a "transaction" is, which keeps it reusable and simple to
  test.
- **Business logic layer** (`manager.py`) — the `Cashbook` class,
  which holds the in-memory list of transactions and implements
  add/delete/search/filter/sort and the report calculations. It talks
  to `JSONStore` through a small interface (`load`/`save`), so the
  storage mechanism could be swapped for CSV or SQLite later without
  touching this layer.
- **Presentation layer** (`reports.py`, `main.py`) — turns the plain
  dictionaries/objects from `Cashbook` into readable console text and
  drives the menu loop.

This separation follows the brief's own guidance: "understand →
design → implement → test → document."

## 3. Implementation
- **OOP**: `Transaction` (data + validation) and `Cashbook`
  (behaviour) are the two central classes. Each `Transaction` gets a
  unique auto-incrementing `id`, which is what filtering/deletion
  operate on.
- **Data structures**: transactions are held in a `list`; monthly
  reports group transactions into a day → list mapping using
  `collections.defaultdict`.
- **Conditionals & loops**: used throughout validation, filtering, and
  the report/menu loops in `main.py`.
- **Input validation**: centralized as static methods on
  `Transaction` — date must match `YYYY-MM-DD`, amount must parse as a
  positive float, type must be "Income" or "Expense" (case-normalized),
  description must be non-blank.
- **Exception handling**: a custom exception hierarchy
  (`CashbookError` and subclasses) makes failures specific
  (`InvalidAmountError`, `InvalidDateError`, `TransactionNotFoundError`,
  `StorageError`, etc.), and `main.py` catches `CashbookError` at each
  menu action so a bad input never crashes the program with a raw
  traceback.
- **File handling / JSON / CSV**: transactions persist as JSON
  (`data/transactions.json`) so types survive round-trips; a CSV
  export feature was added for spreadsheet compatibility, since real
  small-business users commonly want that.
- **Search / filter / sort**: keyword search on description,
  filtering by type or date range, and sorting by date/amount/type/
  description are all implemented as separate `Cashbook` methods
  rather than one overloaded function, which keeps the CLI code simple.
- **Data persistence**: every mutating operation (`add_transaction`,
  `delete_transaction`) immediately writes through to disk, so the
  cashbook survives program restarts.

## 4. Important Technical Decisions
- **JSON over CSV as the primary store**: JSON keeps the `amount`
  field as a real number and made it trivial to add the `id` field
  without redesigning a fixed column format. CSV is still offered as
  an *export* option since it's what most business owners expect to
  open in Excel/Sheets.
- **Validation lives on the model, not the CLI**: this means any
  future front end (a GUI, a web API) reuses the exact same rules
  without duplicating them — the CLI's job is only to catch the
  exceptions and display them.
- **Auto-incrementing integer IDs** rather than requiring the user to
  invent unique identifiers, which keeps deletion and lookups simple
  and avoids duplicate-ID bugs.
- **Case-insensitive Title-casing of the type field** ("income" →
  "Income") so the tool tolerates minor user typing inconsistency
  without silently creating a third, invalid category.

## 5. Testing Performed
14 automated unit tests (`tests/test_cashbook.py`, run via
`unittest`) cover normal use, invalid input (negative/zero/non-numeric
amount, bad date, bad type, empty description), boundary conditions
(deleting a non-existent ID), a duplicate-data scenario, and
correctness of the daily/monthly report math and persistence across
reloads. All 14 pass (`screenshots/02_unit_tests_passing.png`). The
CLI itself was additionally exercised manually end-to-end to confirm
the menu flow and report formatting (`screenshots/01_transactions_and_reports.png`).

## 6. Challenges Encountered & Solutions
- **Keeping report totals correct across categories** (a day with no
  income, or no expense, entries) — solved by always summing over a
  possibly-empty list rather than assuming both types are present.
- **Avoiding ID collisions after entries are deleted** — solved by
  tracking a separate `_next_id` counter (rather than
  `len(transactions) + 1`), so a deleted ID is never reused.
- **Making validation errors useful instead of generic tracebacks** —
  solved with the custom exception hierarchy so the CLI can catch one
  base class (`CashbookError`) and always show a clear message.

## 7. Future Scope
- Editing an existing transaction in place.
- A lightweight GUI (`tkinter`) or web front end using the same
  `Cashbook`/`Transaction` layer unchanged.
- Category/tag support for more granular reporting.
- Yearly summaries and simple charting.

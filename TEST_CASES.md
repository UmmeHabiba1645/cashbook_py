# Test Cases — Small Business Cashbook

All test cases below are implemented as automated unit tests in
`tests/test_cashbook.py` and can be reproduced with:
```bash
python3 -m unittest discover -s tests -v
```

| # | Test Case | Input | Expected Result | Category | Status |
|---|-----------|-------|------------------|----------|--------|
| 1 | Add a normal income transaction (brief's example) | `date=2026-08-20, description="Sale", type=Income, amount=2500` | Transaction created with amount 2500.00; overall balance = 2500.00 | Normal | Pass |
| 2 | Add an expense after an income | Income 2500 then Expense 500 | Overall balance = 2000.00 | Normal | Pass |
| 3 | Negative amount | `amount=-100` | `InvalidAmountError` raised, transaction NOT added | Invalid | Pass |
| 4 | Zero amount | `amount=0` | `InvalidAmountError` raised | Boundary | Pass |
| 5 | Non-numeric amount | `amount="abc"` | `InvalidAmountError` raised | Invalid | Pass |
| 6 | Invalid date format | `date="20-08-2026"` | `InvalidDateError` raised | Invalid | Pass |
| 7 | Invalid transaction type | `type="Profit"` | `InvalidTypeError` raised | Invalid | Pass |
| 8 | Delete a transaction ID that does not exist | `delete_transaction(9999)` | `TransactionNotFoundError` raised | Boundary | Pass |
| 9 | Duplicate transactions (identical data entered twice) | Two identical "Sale / Income / 2500" entries | Both saved, each with a unique auto-generated ID; balance reflects both | Duplicate | Pass |
| 10 | Missing/empty description | `description="   "` | Validation error raised, transaction NOT added | Missing data | Pass |
| 11 | Daily report totals | 2 income/expense entries on one date, 1 entry on a different date | Report totals only include the requested date | Normal | Pass |
| 12 | Monthly report totals | Entries across 2 days in August + 1 entry in July | August totals exclude the July entry; per-day breakdown has 2 rows | Normal | Pass |
| 13 | Case-insensitive search | Search `"grocery"` against description `"Grocery Sale"` | Match found regardless of case | Normal | Pass |
| 14 | Data persistence | Add a transaction, then reload the store from disk in a new `Cashbook` instance | Reloaded cashbook shows the same transaction and balance | Normal | Pass |

## Manual CLI verification
In addition to the automated suite, the CLI (`main.py`) was run
manually to confirm the menu flow, prompts, and formatted report
output. See `screenshots/01_transactions_and_reports.png` for a
sample session showing transactions being listed, a daily report, and
a monthly report, and `screenshots/02_unit_tests_passing.png` for the
full automated test run.

"""
Unit tests for the Small Business Cashbook.

Run with:
    python -m unittest discover -s tests -v

Each test uses a temporary JSON file so tests never touch the real
data/transactions.json used by the CLI.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from cashbook.exceptions import (
    InvalidAmountError,
    InvalidDateError,
    InvalidTypeError,
    TransactionNotFoundError,
)
from cashbook.manager import Cashbook
from cashbook.store import JSONStore


class CashbookTestCase(unittest.TestCase):
    def setUp(self):
        # Fresh temp file per test so tests are isolated from each other.
        fd, self.tmp_path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        os.remove(self.tmp_path)  # let JSONStore create it fresh
        self.store = JSONStore(self.tmp_path)
        self.book = Cashbook(self.store)

    def tearDown(self):
        if os.path.exists(self.tmp_path):
            os.remove(self.tmp_path)

    # ---------------------------------------------------------------- #
    # 1. Normal input - matches the test case from the brief:
    #    ADD Sale 2500 Income
    # ---------------------------------------------------------------- #
    def test_add_normal_income_transaction(self):
        txn = self.book.add_transaction("2026-08-20", "Sale", "Income", 2500)
        self.assertEqual(txn.amount, 2500.0)
        self.assertEqual(txn.type, "Income")
        self.assertEqual(self.book.overall_balance(), 2500.0)

    # ---------------------------------------------------------------- #
    # 2. Normal input - expense reduces the balance correctly
    # ---------------------------------------------------------------- #
    def test_add_expense_reduces_balance(self):
        self.book.add_transaction("2026-08-20", "Sale", "Income", 2500)
        self.book.add_transaction("2026-08-20", "Electricity Bill", "Expense", 500)
        self.assertEqual(self.book.overall_balance(), 2000.0)

    # ---------------------------------------------------------------- #
    # 3. Invalid input - negative / zero amount must be rejected
    # ---------------------------------------------------------------- #
    def test_negative_amount_raises_error(self):
        with self.assertRaises(InvalidAmountError):
            self.book.add_transaction("2026-08-20", "Refund", "Expense", -100)

    def test_zero_amount_raises_error(self):
        with self.assertRaises(InvalidAmountError):
            self.book.add_transaction("2026-08-20", "Nothing", "Income", 0)

    # ---------------------------------------------------------------- #
    # 4. Invalid input - non-numeric amount and bad date format
    # ---------------------------------------------------------------- #
    def test_non_numeric_amount_raises_error(self):
        with self.assertRaises(InvalidAmountError):
            self.book.add_transaction("2026-08-20", "Sale", "Income", "abc")

    def test_invalid_date_format_raises_error(self):
        with self.assertRaises(InvalidDateError):
            self.book.add_transaction("20-08-2026", "Sale", "Income", 100)

    # ---------------------------------------------------------------- #
    # 5. Invalid input - unrecognised transaction type
    # ---------------------------------------------------------------- #
    def test_invalid_type_raises_error(self):
        with self.assertRaises(InvalidTypeError):
            self.book.add_transaction("2026-08-20", "Sale", "Profit", 100)

    # ---------------------------------------------------------------- #
    # 6. Boundary - deleting a transaction that does not exist
    # ---------------------------------------------------------------- #
    def test_delete_nonexistent_transaction_raises_error(self):
        with self.assertRaises(TransactionNotFoundError):
            self.book.delete_transaction(9999)

    # ---------------------------------------------------------------- #
    # 7. Duplicate-data scenario - identical entries are both kept,
    #    each with its own unique auto-generated ID
    # ---------------------------------------------------------------- #
    def test_duplicate_transactions_get_unique_ids(self):
        t1 = self.book.add_transaction("2026-08-20", "Sale", "Income", 2500)
        t2 = self.book.add_transaction("2026-08-20", "Sale", "Income", 2500)
        self.assertNotEqual(t1.id, t2.id)
        self.assertEqual(self.book.overall_balance(), 5000.0)

    # ---------------------------------------------------------------- #
    # 8. Missing-data scenario - empty description is rejected
    # ---------------------------------------------------------------- #
    def test_empty_description_raises_error(self):
        with self.assertRaises(Exception):
            self.book.add_transaction("2026-08-20", "   ", "Income", 100)

    # ---------------------------------------------------------------- #
    # 9. Daily report correctness
    # ---------------------------------------------------------------- #
    def test_daily_report_totals(self):
        self.book.add_transaction("2026-08-20", "Sale", "Income", 2500)
        self.book.add_transaction("2026-08-20", "Rent", "Expense", 1000)
        self.book.add_transaction("2026-08-21", "Sale", "Income", 300)  # different day
        summary = self.book.daily_report("2026-08-20")
        self.assertEqual(summary["income"], 2500)
        self.assertEqual(summary["expense"], 1000)
        self.assertEqual(summary["balance"], 1500)
        self.assertEqual(summary["count"], 2)

    # ---------------------------------------------------------------- #
    # 10. Monthly report correctness across multiple days
    # ---------------------------------------------------------------- #
    def test_monthly_report_totals(self):
        self.book.add_transaction("2026-08-01", "Sale", "Income", 1000)
        self.book.add_transaction("2026-08-15", "Sale", "Income", 500)
        self.book.add_transaction("2026-08-20", "Supplies", "Expense", 300)
        self.book.add_transaction("2026-07-30", "Sale", "Income", 999)  # different month
        summary = self.book.monthly_report(2026, 8)
        self.assertEqual(summary["income"], 1500)
        self.assertEqual(summary["expense"], 300)
        self.assertEqual(summary["balance"], 1200)
        self.assertEqual(len(summary["daily_breakdown"]), 3)

    # ---------------------------------------------------------------- #
    # 11. Search is case-insensitive and matches partial description
    # ---------------------------------------------------------------- #
    def test_search_case_insensitive(self):
        self.book.add_transaction("2026-08-20", "Grocery Sale", "Income", 100)
        results = self.book.search("grocery")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].description, "Grocery Sale")

    # ---------------------------------------------------------------- #
    # 12. Data persistence - reloading from disk restores transactions
    # ---------------------------------------------------------------- #
    def test_data_persists_across_reload(self):
        self.book.add_transaction("2026-08-20", "Sale", "Income", 2500)
        reloaded_store = JSONStore(self.tmp_path)
        reloaded_book = Cashbook(reloaded_store)
        self.assertEqual(len(reloaded_book.list_transactions()), 1)
        self.assertEqual(reloaded_book.overall_balance(), 2500.0)


if __name__ == "__main__":
    unittest.main()

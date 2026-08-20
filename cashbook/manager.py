"""
Core business logic for the Cashbook application.

The Cashbook class owns the in-memory list of Transaction objects and
is responsible for: adding/deleting entries, searching & filtering,
sorting, computing balances, and producing daily/monthly reports.
Persistence is delegated to a JSONStore instance (dependency injected)
so the logic here stays storage-agnostic and easy to unit test.
"""

import csv
from collections import defaultdict
from datetime import datetime

from .exceptions import TransactionNotFoundError
from .models import Transaction


class Cashbook:
    def __init__(self, store):
        self.store = store
        self._transactions = []
        self._next_id = 1
        self._load()

    # ------------------------------------------------------------------ #
    # Persistence
    # ------------------------------------------------------------------ #
    def _load(self):
        records = self.store.load()
        self._transactions = [Transaction.from_dict(r) for r in records]
        if self._transactions:
            self._next_id = max(t.id for t in self._transactions) + 1

    def _persist(self):
        self.store.save([t.to_dict() for t in self._transactions])

    # ------------------------------------------------------------------ #
    # CRUD operations
    # ------------------------------------------------------------------ #
    def add_transaction(self, date, description, type_, amount):
        """Validate and add a new transaction. Returns the created Transaction."""
        txn = Transaction(date=date, description=description, type_=type_, amount=amount)
        txn.id = self._next_id
        self._next_id += 1
        self._transactions.append(txn)
        self._persist()
        return txn

    def delete_transaction(self, txn_id):
        for i, txn in enumerate(self._transactions):
            if txn.id == txn_id:
                del self._transactions[i]
                self._persist()
                return
        raise TransactionNotFoundError(f"No transaction with id {txn_id}.")

    def get_transaction(self, txn_id):
        for txn in self._transactions:
            if txn.id == txn_id:
                return txn
        raise TransactionNotFoundError(f"No transaction with id {txn_id}.")

    def list_transactions(self):
        """Return all transactions sorted by date (oldest first)."""
        return sorted(self._transactions, key=lambda t: (t.date, t.id))

    # ------------------------------------------------------------------ #
    # Search / filter / sort
    # ------------------------------------------------------------------ #
    def search(self, keyword):
        """Case-insensitive search on the description field."""
        keyword = keyword.lower().strip()
        return [t for t in self._transactions if keyword in t.description.lower()]

    def filter_by_type(self, type_):
        type_ = type_.strip().title()
        return [t for t in self._transactions if t.type == type_]

    def filter_by_date_range(self, start_date=None, end_date=None):
        results = self._transactions
        if start_date:
            results = [t for t in results if t.date >= start_date]
        if end_date:
            results = [t for t in results if t.date <= end_date]
        return sorted(results, key=lambda t: (t.date, t.id))

    def sort_transactions(self, by="date", descending=False):
        key_funcs = {
            "date": lambda t: (t.date, t.id),
            "amount": lambda t: t.amount,
            "type": lambda t: t.type,
            "description": lambda t: t.description.lower(),
        }
        key_func = key_funcs.get(by, key_funcs["date"])
        return sorted(self._transactions, key=key_func, reverse=descending)

    # ------------------------------------------------------------------ #
    # Reports
    # ------------------------------------------------------------------ #
    def overall_balance(self):
        return round(sum(t.signed_amount() for t in self._transactions), 2)

    def _summarize(self, transactions):
        income = round(sum(t.amount for t in transactions if t.type == "Income"), 2)
        expense = round(sum(t.amount for t in transactions if t.type == "Expense"), 2)
        return {
            "income": income,
            "expense": expense,
            "balance": round(income - expense, 2),
            "count": len(transactions),
        }

    def daily_report(self, date):
        """Return a summary dict for a single day (YYYY-MM-DD)."""
        day_txns = [t for t in self._transactions if t.date == date]
        summary = self._summarize(day_txns)
        summary["date"] = date
        summary["transactions"] = sorted(day_txns, key=lambda t: t.id)
        return summary

    def monthly_report(self, year, month):
        """Return a summary dict for a given month, plus a per-day breakdown."""
        month_prefix = f"{int(year):04d}-{int(month):02d}"
        month_txns = [t for t in self._transactions if t.date.startswith(month_prefix)]
        summary = self._summarize(month_txns)
        summary["month"] = month_prefix

        by_day = defaultdict(list)
        for t in month_txns:
            by_day[t.date].append(t)

        daily_breakdown = []
        for day in sorted(by_day.keys()):
            daily_breakdown.append({"date": day, **self._summarize(by_day[day])})

        summary["daily_breakdown"] = daily_breakdown
        summary["transactions"] = sorted(month_txns, key=lambda t: (t.date, t.id))
        return summary

    # ------------------------------------------------------------------ #
    # Export
    # ------------------------------------------------------------------ #
    def export_csv(self, filepath):
        transactions = self.list_transactions()
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Date", "Description", "Type", "Amount"])
            for t in transactions:
                writer.writerow([t.id, t.date, t.description, t.type, t.amount])
        return filepath

    @staticmethod
    def today():
        return datetime.now().strftime("%Y-%m-%d")

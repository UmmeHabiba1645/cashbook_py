#!/usr/bin/env python3
"""
Small Business Cashbook - CLI entry point.

Run:
    python main.py

Menu-driven console application to record income/expense transactions
and generate daily/monthly cash reports for a small business.
"""

import os
import sys

from cashbook.exceptions import CashbookError
from cashbook.manager import Cashbook
from cashbook.reports import format_daily_report, format_monthly_report
from cashbook.store import JSONStore

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "transactions.json")

MENU = """
==================================================
        SMALL BUSINESS CASHBOOK
==================================================
1. Add Transaction
2. View All Transactions
3. Search Transactions (by description)
4. Filter Transactions (by type / date range)
5. Daily Report
6. Monthly Report
7. Overall Balance
8. Delete Transaction
9. Export to CSV
0. Exit
==================================================
"""


def prompt(text):
    return input(text).strip()


def add_transaction_flow(book):
    print("\n-- Add Transaction --")
    date = prompt("Date (YYYY-MM-DD), leave blank for today: ")
    if not date:
        date = Cashbook.today()
    description = prompt("Description: ")
    type_ = prompt("Type (Income/Expense): ")
    amount = prompt("Amount: ")
    try:
        txn = book.add_transaction(date, description, type_, amount)
        print(f"Added: {txn}")
    except CashbookError as e:
        print(f"Error: {e}")


def view_all_flow(book):
    print("\n-- All Transactions --")
    txns = book.list_transactions()
    if not txns:
        print("No transactions recorded yet.")
        return
    for t in txns:
        print(t)
    print(f"\nOverall Balance: {book.overall_balance():,.2f}")


def search_flow(book):
    keyword = prompt("\nSearch keyword: ")
    results = book.search(keyword)
    if not results:
        print("No matching transactions found.")
        return
    for t in sorted(results, key=lambda t: (t.date, t.id)):
        print(t)


def filter_flow(book):
    print("\n1. Filter by Type\n2. Filter by Date Range")
    choice = prompt("Choose: ")
    if choice == "1":
        type_ = prompt("Type (Income/Expense): ")
        try:
            results = book.filter_by_type(type_)
        except CashbookError as e:
            print(f"Error: {e}")
            return
        if not results:
            print("No matching transactions found.")
            return
        for t in sorted(results, key=lambda t: (t.date, t.id)):
            print(t)
    elif choice == "2":
        start = prompt("Start date (YYYY-MM-DD, blank = no limit): ") or None
        end = prompt("End date (YYYY-MM-DD, blank = no limit): ") or None
        results = book.filter_by_date_range(start, end)
        if not results:
            print("No matching transactions found.")
            return
        for t in results:
            print(t)
    else:
        print("Invalid choice.")


def daily_report_flow(book):
    date = prompt("\nDate (YYYY-MM-DD), blank = today: ") or Cashbook.today()
    summary = book.daily_report(date)
    print(format_daily_report(summary))


def monthly_report_flow(book):
    year = prompt("\nYear (e.g. 2026): ")
    month = prompt("Month (1-12): ")
    try:
        summary = book.monthly_report(year, month)
        print(format_monthly_report(summary))
    except (ValueError, TypeError):
        print("Error: Year and month must be valid numbers.")


def delete_flow(book):
    txn_id = prompt("\nTransaction ID to delete: ")
    try:
        book.delete_transaction(int(txn_id))
        print("Transaction deleted.")
    except ValueError:
        print("Error: ID must be a number.")
    except CashbookError as e:
        print(f"Error: {e}")


def export_flow(book):
    path = prompt("\nExport filename (default: export.csv): ") or "export.csv"
    try:
        saved_path = book.export_csv(path)
        print(f"Exported to {saved_path}")
    except CashbookError as e:
        print(f"Error: {e}")


def main():
    store = JSONStore(DATA_FILE)
    book = Cashbook(store)

    actions = {
        "1": add_transaction_flow,
        "2": view_all_flow,
        "3": search_flow,
        "4": filter_flow,
        "5": daily_report_flow,
        "6": monthly_report_flow,
        "7": lambda b: print(f"\nOverall Balance: {b.overall_balance():,.2f}"),
        "8": delete_flow,
        "9": export_flow,
    }

    while True:
        print(MENU)
        choice = prompt("Select an option: ")
        if choice == "0":
            print("Goodbye!")
            sys.exit(0)
        action = actions.get(choice)
        if action:
            action(book)
        else:
            print("Invalid option. Please try again.")


if __name__ == "__main__":
    main()

"""
Console formatting helpers for reports.

Kept separate from manager.py so that the business logic (Cashbook)
doesn't know anything about how numbers get printed - manager.py
returns plain dictionaries, and this module turns them into
human-readable text.
"""

MONTH_NAMES = [
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]


def format_currency(value):
    return f"{value:,.2f}"


def format_daily_report(summary):
    lines = []
    lines.append(f"\n===== Daily Report: {summary['date']} =====")
    if not summary["transactions"]:
        lines.append("No transactions recorded for this date.")
    else:
        for t in summary["transactions"]:
            lines.append(str(t))
    lines.append("-" * 45)
    lines.append(f"Total Income : {format_currency(summary['income'])}")
    lines.append(f"Total Expense: {format_currency(summary['expense'])}")
    lines.append(f"Net Balance  : {format_currency(summary['balance'])}")
    return "\n".join(lines)


def format_monthly_report(summary):
    year, month = summary["month"].split("-")
    month_name = MONTH_NAMES[int(month)]
    lines = []
    lines.append(f"\n===== Monthly Report: {month_name} {year} =====")
    if not summary["daily_breakdown"]:
        lines.append("No transactions recorded for this month.")
    else:
        lines.append(f"{'Date':<12}{'Income':>14}{'Expense':>14}{'Balance':>14}")
        lines.append("-" * 54)
        for day in summary["daily_breakdown"]:
            lines.append(
                f"{day['date']:<12}{format_currency(day['income']):>14}"
                f"{format_currency(day['expense']):>14}"
                f"{format_currency(day['balance']):>14}"
            )
    lines.append("-" * 54)
    lines.append(f"Total Income : {format_currency(summary['income'])}")
    lines.append(f"Total Expense: {format_currency(summary['expense'])}")
    lines.append(f"Net Balance  : {format_currency(summary['balance'])}")
    lines.append(f"Transactions : {summary['count']}")
    return "\n".join(lines)

"""
Custom exception classes used across the Cashbook application.

Using dedicated exception types (instead of raising bare ValueError /
Exception everywhere) makes error handling in the CLI layer explicit
and easy to reason about.
"""


class CashbookError(Exception):
    """Base class for all Cashbook-specific errors."""


class InvalidDateError(CashbookError):
    """Raised when a date string is missing or not in YYYY-MM-DD format."""


class InvalidAmountError(CashbookError):
    """Raised when an amount is missing, non-numeric, or not positive."""


class InvalidTypeError(CashbookError):
    """Raised when the transaction type is not 'Income' or 'Expense'."""


class InvalidDescriptionError(CashbookError):
    """Raised when the description is empty or blank."""


class TransactionNotFoundError(CashbookError):
    """Raised when a transaction id does not exist in the cashbook."""


class StorageError(CashbookError):
    """Raised when the data file cannot be read or written."""

"""
Data model for a single cashbook transaction.
"""

from datetime import datetime

from .exceptions import (
    InvalidAmountError,
    InvalidDateError,
    InvalidDescriptionError,
    InvalidTypeError,
)

VALID_TYPES = ("Income", "Expense")
DATE_FORMAT = "%Y-%m-%d"


class Transaction:
    """
    Represents a single income or expense entry.

    Attributes:
        id (int): Unique identifier assigned by the Cashbook manager.
        date (str): Date of the transaction, format YYYY-MM-DD.
        description (str): Short description of the transaction.
        type (str): Either "Income" or "Expense".
        amount (float): Positive amount of money.
    """

    def __init__(self, date, description, type_, amount, id_=None):
        self.date = self._validate_date(date)
        self.description = self._validate_description(description)
        self.type = self._validate_type(type_)
        self.amount = self._validate_amount(amount)
        self.id = id_  # Assigned by Cashbook when the transaction is stored

    # ------------------------------------------------------------------ #
    # Validation helpers (raise specific exceptions on bad input)
    # ------------------------------------------------------------------ #
    @staticmethod
    def _validate_date(date_str):
        if not date_str or not isinstance(date_str, str):
            raise InvalidDateError("Date is required and must be a string.")
        try:
            datetime.strptime(date_str.strip(), DATE_FORMAT)
        except ValueError:
            raise InvalidDateError(
                f"Invalid date '{date_str}'. Expected format: YYYY-MM-DD."
            )
        return date_str.strip()

    @staticmethod
    def _validate_description(description):
        if not description or not str(description).strip():
            raise InvalidDescriptionError("Description cannot be empty.")
        return str(description).strip()

    @staticmethod
    def _validate_type(type_):
        if not type_ or str(type_).strip().title() not in VALID_TYPES:
            raise InvalidTypeError(
                f"Type must be one of {VALID_TYPES}, got '{type_}'."
            )
        return str(type_).strip().title()

    @staticmethod
    def _validate_amount(amount):
        try:
            amount = float(amount)
        except (TypeError, ValueError):
            raise InvalidAmountError(f"Amount must be numeric, got '{amount}'.")
        if amount <= 0:
            raise InvalidAmountError("Amount must be a positive number.")
        return round(amount, 2)

    # ------------------------------------------------------------------ #
    # Serialization
    # ------------------------------------------------------------------ #
    def to_dict(self):
        return {
            "id": self.id,
            "date": self.date,
            "description": self.description,
            "type": self.type,
            "amount": self.amount,
        }

    @classmethod
    def from_dict(cls, data):
        txn = cls(
            date=data["date"],
            description=data["description"],
            type_=data["type"],
            amount=data["amount"],
            id_=data.get("id"),
        )
        return txn

    def signed_amount(self):
        """Return the amount as positive (Income) or negative (Expense)."""
        return self.amount if self.type == "Income" else -self.amount

    def __repr__(self):
        return (
            f"Transaction(id={self.id}, date={self.date!r}, "
            f"type={self.type!r}, amount={self.amount}, "
            f"description={self.description!r})"
        )

    def __str__(self):
        sign = "+" if self.type == "Income" else "-"
        return (
            f"[{self.id:>4}] {self.date}  {self.type:<7}  "
            f"{sign}{self.amount:>10.2f}  {self.description}"
        )

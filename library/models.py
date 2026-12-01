"""Plain data classes for the library domain."""

from dataclasses import dataclass
from datetime import date


@dataclass
class Book:
    isbn: object  # str or int (ints may exceed 64 bits)
    title: str
    author: str
    copies_total: int
    copies_available: int


@dataclass
class Member:
    member_id: object
    name: str


@dataclass
class Loan:
    loan_id: int
    isbn: object
    member_id: object
    loan_date: date
    due_date: date
    returned: bool = False


@dataclass
class ReturnResult:
    loan: Loan
    fine_pence: int
    next_loan: object = None  # Loan given automatically to the next reserver

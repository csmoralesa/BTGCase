from dataclasses import dataclass
from datetime import date
from enum import StrEnum


class LoanStatus(StrEnum):
    ACTIVE = "active"
    RETURNED = "returned"


@dataclass(frozen=True)
class Loan:
    id: str
    user_id: str
    book_id: str
    borrowed_at: date
    due_at: date
    returned_at: date | None = None
    fine_amount: float = 0.0
    status: LoanStatus = LoanStatus.ACTIVE
    renewals_count: int = 0

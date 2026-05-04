from __future__ import annotations

from app.domains.loans.entities import Loan, LoanStatus
from app.domains.loans.repositories import LoanRepository


class InMemoryLoanRepository(LoanRepository):
    def __init__(self) -> None:
        self._loans: dict[str, Loan] = {}

    def list(self) -> list[Loan]:
        return list(self._loans.values())

    def get_by_id(self, loan_id: str) -> Loan | None:
        return self._loans.get(loan_id)

    def create(self, loan: Loan) -> Loan:
        self._loans[loan.id] = loan
        return loan

    def update(self, loan: Loan) -> Loan:
        self._loans[loan.id] = loan
        return loan

    def list_by_user(self, user_id: str) -> list[Loan]:
        return [loan for loan in self._loans.values() if loan.user_id == user_id]

    def list_by_book(self, book_id: str) -> list[Loan]:
        return [loan for loan in self._loans.values() if loan.book_id == book_id]

    def list_by_status(self, status: LoanStatus) -> list[Loan]:
        return [loan for loan in self._loans.values() if loan.status == status]

    def clear(self) -> None:
        self._loans.clear()

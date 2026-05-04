from __future__ import annotations

from abc import ABC, abstractmethod

from app.domains.loans.entities import Loan, LoanStatus


class LoanRepository(ABC):
    @abstractmethod
    def list(self) -> list[Loan]:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, loan_id: str) -> Loan | None:
        raise NotImplementedError

    @abstractmethod
    def create(self, loan: Loan) -> Loan:
        raise NotImplementedError

    @abstractmethod
    def update(self, loan: Loan) -> Loan:
        raise NotImplementedError

    @abstractmethod
    def list_by_user(self, user_id: str) -> list[Loan]:
        raise NotImplementedError

    @abstractmethod
    def list_by_book(self, book_id: str) -> list[Loan]:
        raise NotImplementedError

    @abstractmethod
    def list_by_status(self, status: LoanStatus) -> list[Loan]:
        raise NotImplementedError
